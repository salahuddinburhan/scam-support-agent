"""Loopback-only explorer for documented, read-only agent status interfaces."""

from argparse import ArgumentParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
from urllib.error import URLError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

from service import setting

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "docs/submission/evidence.html"
DASHBOARD_CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; "
                 "img-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
DASHBOARD_ASSETS = {
    "/dashboard": ("index.html", "text/html"),
    "/dashboard/": ("index.html", "text/html"),
    "/dashboard/assets/dashboard.css": ("assets/dashboard.css", "text/css"),
    "/dashboard/src/app.js": ("src/app.js", "text/javascript"),
    "/dashboard/src/components.js": ("src/components.js", "text/javascript"),
    "/dashboard/src/data.js": ("src/data.js", "text/javascript"),
    "/dashboard/src/analytics.js": ("src/analytics.js", "text/javascript"),
    "/dashboard/src/charts.js": ("src/charts.js", "text/javascript"),
    "/dashboard/evidence/overview.json": ("evidence/overview.json", "application/json"),
    "/dashboard/evidence/analytics.json": ("evidence/analytics.json", "application/json"),
}
ACTION = re.compile(r"A-(?:0[1-9]|1[01])")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def status(agent_port, token):
    if not token:
        raise ValueError("Configure the local simulator token")
    transport = build_opener(ProxyHandler({}), NoRedirect())

    def get(route):
        request = Request(f"http://127.0.0.1:{agent_port}{route}", headers={"X-Sim-Token": token})
        with transport.open(request, timeout=2) as response:
            raw = response.read(65537)
            if len(raw) > 65536:
                raise ValueError("Agent status response exceeds its size limit")
            return json.loads(raw)

    policy, stages, audit = (get(route) for route in ("/policy", "/stages", "/audit/verify"))
    if (type(policy) is not dict or type(stages) is not dict or type(audit) is not dict
            or type(audit.get("ok")) is not bool or not re.fullmatch(r"[0-9]+\.[0-9]+", str(policy.get("version", "")))):
        raise ValueError("Unexpected agent status")
    safe_stages = {}
    for action, entry in stages.items():
        stage = entry.get("stage") if type(entry) is dict else None
        if not ACTION.fullmatch(action) or stage not in ("shadow", "approval", "autonomous"):
            raise ValueError("Unexpected stage status")
        safe_stages[action] = stage
    return {"policy_version": policy["version"], "stages": safe_stages, "audit_ok": audit["ok"]}


def serve_frontend(port, agent_port):
    token = setting("SIM_TOKEN")

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.headers.get("Host") not in (f"127.0.0.1:{port}", f"localhost:{port}"):
                return self.send_error(403)
            if self.path == "/":
                return self.send_data(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            if self.path in DASHBOARD_ASSETS:
                relative_path, kind = DASHBOARD_ASSETS[self.path]
                try:
                    asset = (ROOT / "frontend" / relative_path).read_bytes()
                except OSError:
                    return self.send_error(404)
                return self.send_data(200, asset, f"{kind}; charset=utf-8", csp=DASHBOARD_CSP)
            if self.path != "/status":
                return self.send_error(404)
            try:
                data = status(agent_port, token)
            except (OSError, ValueError, URLError):
                return self.send_data(503, b'{"unavailable":true}', "application/json")
            self.send_data(200, json.dumps(data).encode(), "application/json")

        def send_data(self, code, data, kind, *, csp=None):
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            if csp:
                self.send_header("Content-Security-Policy", csp)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        server.serve_forever()


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=9020)
    parser.add_argument("--agent-port", type=int, default=9000)
    args = parser.parse_args()
    serve_frontend(args.port, args.agent_port)
