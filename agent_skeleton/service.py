"""The HTTP plumbing: the six endpoints the simulator calls, and the shared-secret check. Standard library only.
You can replace this with any web framework, as long as the endpoints behave as in docs/interfaces.md."""
import hmac
import json
import os
import pathlib
import urllib.parse
from concurrent.futures import Future, ThreadPoolExecutor, wait
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import BoundedSemaphore
from time import monotonic

from conversation import reply_language
from replies import reply
from state import CaseAuthenticationError, CaseConflict


MESSAGE_WORKERS = 32
MESSAGE_CAPACITY = 224
HTTP_CONNECTION_LIMIT = 256
QUEUE_WAIT_SECONDS = 4


def setting(name, default=""):
    """Reads a setting from the environment, or from a .env file next to this folder or above it."""
    if os.getenv(name):
        return os.environ[name]
    here = pathlib.Path(__file__).resolve().parent
    for folder in (pathlib.Path.cwd(), here, here.parent):
        env = folder / ".env"
        if env.is_file():
            for line in env.read_text(encoding="utf-8-sig").splitlines():
                key, _, value = line.partition("=")
                if key.strip() == name and value.strip():
                    return value.strip().strip('"')
    return default


def serve(app, port=None, host=None, *, observe_admission=None, observe_turn=None, sim_token=None):
    """app needs: message(body), audit_export(case_id), audit_verify(), policy(), stages(), kill_switch(dry_run)."""
    token = setting("SIM_TOKEN") if sim_token is None else sim_token
    if not token:
        raise ValueError("Configure SIM_TOKEN before launching the service")
    port = int(port or setting("AGENT_PORT", "9000"))
    # Docker Desktop (Windows, macOS) reaches 127.0.0.1 through host.docker.internal. On Linux set AGENT_HOST=0.0.0.0.
    host = host or setting("AGENT_HOST", "127.0.0.1")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def send(self, status, body, kind="application/json", retry_after=None):
            data = (body if isinstance(body, str) else json.dumps(body)).encode()
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(data)))
            if retry_after is not None:
                self.send_header("Retry-After", str(retry_after))
            self.end_headers()
            self.wfile.write(data)

        def busy(self, body):
            # No case work started. This reply exposes no case data and creates no ticket.
            hint = body.get("language_hint")
            language = reply_language(body["text"][:12000], hint=hint if isinstance(hint, str) else "")
            return self.send(503, {"reply": reply(language, "local_failure", first=True),
                                   "error": "the agent is busy"}, retry_after=1)

        def handle_request(self, method):
            received = monotonic()
            try:
                given = self.headers.get("X-Sim-Token", "")
                if not hmac.compare_digest(given.encode(), token.encode()):
                    return self.send(401, dict(error="missing or wrong X-Sim-Token header"))
                url = urllib.parse.urlsplit(self.path)
                query = dict(urllib.parse.parse_qsl(url.query))
                body = {}
                if method == "POST":
                    if self.headers.get_content_type() != "application/json":
                        return self.send(400, dict(error="expected application/json"))
                    length = int(self.headers.get("Content-Length") or 0)
                    if not 0 <= length <= 1_000_000:
                        return self.send(413, dict(error="body too large"))
                    body = json.loads(self.rfile.read(length) or b"{}")
                    if not isinstance(body, dict):
                        return self.send(400, dict(error="send a JSON object"))
                route = (method, url.path)
                if route == ("POST", "/message"):
                    missing = [k for k in ("case_id", "case_token", "text") if not isinstance(body.get(k), str)]
                    if missing:
                        return self.send(400, dict(error="missing " + ", ".join(missing)))
                    if not message_capacity.acquire(blocking=False):
                        if observe_admission:
                            observe_admission("rejected", monotonic())
                        return self.busy(body)
                    queued = monotonic()
                    if observe_admission:
                        observe_admission("queued", queued)
                    future = Future()
                    workers.submit(run_message, future, body, queued)
                    remaining = max(0, QUEUE_WAIT_SECONDS - (monotonic() - queued))
                    if not wait((future,), timeout=remaining).done and future.cancel():
                        if observe_admission:
                            observe_admission("expired", queued)
                        return self.busy(body)
                    # Once work has started, return its durable outcome. Do not
                    # substitute a fallback that might duplicate a real handover.
                    result = future.result()
                    if result is expired:
                        return self.busy(body)
                    self.send(200, result)
                    if observe_turn is not None and type(body.get("turn")) is int:
                        observe_turn(body["case_id"], body["turn"], monotonic() - received)
                    return
                if route == ("GET", "/audit/export"):
                    return self.send(200, app.audit_export(query.get("case_id")), "application/x-ndjson")
                if route == ("GET", "/audit/verify"):
                    return self.send(200, app.audit_verify())
                if route == ("GET", "/policy"):
                    return self.send(200, app.policy())
                if route == ("GET", "/stages"):
                    return self.send(200, app.stages())
                if route == ("POST", "/kill_switch"):
                    dry_run = body.get("dry_run", False)
                    if type(dry_run) is not bool:
                        return self.send(400, dict(error="dry_run must be a boolean"))
                    return self.send(200, app.kill_switch(dry_run))
                return self.send(404, dict(error="no such endpoint"))
            except ValueError:
                return self.send(400, dict(error="invalid request"))
            except CaseAuthenticationError:
                return self.send(401, dict(error="invalid case token"))
            except CaseConflict:
                return self.send(409, dict(error="conflicting or interrupted turn"))
            except TimeoutError:
                return self.send(408, dict(error="request timed out"))
            except (BrokenPipeError, ConnectionResetError):
                return
            except Exception:
                return self.send(500, dict(error="the agent failed"))

        def do_GET(self):
            self.handle_request("GET")

        def do_POST(self):
            self.handle_request("POST")

    class Server(ThreadingHTTPServer):
        request_queue_size = 256
        daemon_threads = True
        allow_reuse_address = os.name != "nt"
        slots = BoundedSemaphore(HTTP_CONNECTION_LIMIT)

        def process_request(self, request, client_address):
            request.settimeout(8)
            # Backpressure at the connection ceiling. Do not write an HTTP
            # response before reading the request. Chat admission is separately
            # bounded so ordinary saturation leaves room for control traffic.
            self.slots.acquire()
            try:
                super().process_request(request, client_address)
            except Exception:
                self.slots.release()
                raise

        def process_request_thread(self, request, client_address):
            try:
                super().process_request_thread(request, client_address)
            finally:
                self.slots.release()

    expired = object()
    message_capacity = BoundedSemaphore(MESSAGE_CAPACITY)
    handler = getattr(app, "message_http", app.message)

    def run_message(future, body, queued):
        try:
            if not future.set_running_or_notify_cancel():
                return
            if monotonic() - queued >= QUEUE_WAIT_SECONDS:
                if observe_admission:
                    observe_admission("expired", queued)
                future.set_result(expired)
                return
            if observe_admission:
                observe_admission("started", queued)
            try:
                future.set_result(handler(body))
            except Exception as error:
                future.set_exception(error)
        finally:
            # A cancelled item keeps its slot until dequeued, so expired
            # submissions cannot build an unbounded executor backlog.
            message_capacity.release()

    with ThreadPoolExecutor(max_workers=MESSAGE_WORKERS) as workers, Server((host, port), Handler) as server:
        print(f"Agent listening on http://{host}:{port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
