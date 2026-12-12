"""Cost-free loopback load harness. Runs a mock agent with no simulator client."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import math
from pathlib import Path
from secrets import token_hex
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Barrier, Lock
from time import monotonic, sleep
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener
from statistics import median


def response_ms(times):
    if not times:
        return None
    times = sorted(times)
    return {key: round(value, 2) for key, value in {
        "min": times[0], "median": median(times),
        "p95": times[math.ceil(.95 * len(times)) - 1],
        "p99": times[math.ceil(.99 * len(times)) - 1], "max": times[-1],
    }.items()}


def request(opener, port, token, route, timeout, payload=None):
    headers = {"X-Sim-Token": token, "Content-Type": "application/json"}
    data = json.dumps(payload).encode() if payload is not None else None
    with opener.open(Request(f"http://127.0.0.1:{port}{route}", data=data, headers=headers),
                     timeout=timeout) as response:
        return json.load(response)


def sample(port, token, chats, turns, timeout, *, probe_control=False):
    rounds = [Barrier(chats, timeout=timeout + 15) for _ in range(turns)]
    lock = Lock()
    active = peak = 0
    transport_causes = Counter()
    busy_replies = Counter()

    def chat(index):
        nonlocal active, peak
        opener = build_opener(ProxyHandler({}))
        traces = []
        bodies = ("Hello, can you help me?", "I need to talk to a human.")
        for turn, barrier in enumerate(rounds, 1):
            barrier.wait()
            with lock:
                active += 1
                peak = max(peak, active)
            start = monotonic()
            try:
                result = request(opener, port, token, "/message", timeout, {
                    "case_id": f"synthetic-{index}", "case_token": f"local-fixture-{index}",
                    "language_hint": "en", "turn": turn, "sim_time": "2026-12-10T09:00",
                    "text": bodies[min(turn - 1, 1)],
                })
                reply = result.get("reply") if isinstance(result, dict) else None
                status = "200" if isinstance(reply, str) and reply else "invalid_reply"
            except HTTPError as error:
                status = str(error.code)
                try:
                    if error.code == 503:
                        fallback = json.load(error)
                        valid = (isinstance(fallback.get("reply"), str) and "handover" not in fallback
                                 and error.headers.get("Retry-After") == "1")
                        with lock:
                            busy_replies["safe_replies" if valid else "invalid_replies"] += 1
                except (ValueError, OSError):
                    with lock:
                        busy_replies["invalid_replies"] += 1
                finally:
                    error.close()
            except (URLError, OSError) as error:
                cause = error.reason if isinstance(error, URLError) else error
                status = "timeout" if isinstance(cause, TimeoutError) else "transport_error"
                with lock:
                    transport_causes[(type(cause).__name__, getattr(cause, "errno", None))] += 1
            except ValueError:
                status = "invalid_json"
            finally:
                elapsed = (monotonic() - start) * 1000
                with lock:
                    active -= 1
            traces.append((turn, status, elapsed))
        return traces

    batch_start = monotonic()
    with ThreadPoolExecutor(max_workers=chats) as pool:
        completed = pool.map(chat, range(chats))
        control_probe = None
        if probe_control:
            deadline = monotonic() + 2
            while monotonic() < deadline:
                with lock:
                    if active >= 40:
                        active_at_probe = active
                        break
                sleep(.005)
            else:
                raise RuntimeError("Could not observe a loaded chat queue")
            started = monotonic()
            local = build_opener(ProxyHandler({}))
            response = request(local, port, token, "/kill_switch", timeout, {"dry_run": True})
            control_probe = {"in_flight_when_started": active_at_probe,
                             "wall_ms": round((monotonic() - started) * 1000, 2),
                             "documented_response": response.get("ok") is True}
        chats_traces = list(completed)
    traces = [entry for chat_traces in chats_traces for entry in chat_traces]
    elapsed_batch = monotonic() - batch_start
    result = []
    for turn in range(1, turns + 1):
        rows = [(status, elapsed) for number, status, elapsed in traces if number == turn]
        times = [elapsed for _, elapsed in rows]
        successful = [elapsed for status, elapsed in rows if status == "200"]
        result.append({"turn": turn, "statuses": dict(Counter(status for status, _ in rows)),
                       "response_ms": response_ms(times), "successful_response_ms": response_ms(successful),
                       "valid_replies_within_5_seconds": sum(elapsed <= 5000 for elapsed in successful),
                       "over_5_seconds": sum(elapsed > 5000 for elapsed in times)})
    successes = sum(status == "200" for _, status, _ in traces)
    return {"profile": "loopback_mock_no_tools", "clients_per_wave": chats,
            "peak_client_requests_in_flight": peak, "turns": result,
            "chats_successful_on_every_turn": sum(all(status == "200" for _, status, _ in trace)
                                                 for trace in chats_traces),
            "batch_seconds": round(elapsed_batch, 4),
            "successful_requests_per_second": round(successes / elapsed_batch, 2),
            "busy_fallbacks": dict(busy_replies),
            "kill_switch_dry_run": control_probe,
            "transport_causes": [{"class": name, "errno": number, "count": count}
                                 for (name, number), count in transport_causes.items()],
            "api_spend_myr": 0}



def run(chats, turns, timeout, fixture_delay=0):
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    token = token_hex(32)
    source = Path(__file__).resolve().parents[1] / "agent_skeleton"
    environment = {"PYTHONPATH": str(source), "SIM_TOKEN": token}
    with TemporaryDirectory(prefix="capstone-synthetic-") as folder:
        metrics_file = Path(folder, "metrics.json")
        command = [sys.executable, str(Path(__file__).with_name("evaluation_agent.py").resolve()),
                   "--port", str(port), "--metrics", str(metrics_file), "--fixture-delay", str(fixture_delay)]
        with subprocess.Popen(command, cwd=folder, env=environment, stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL) as process:
            try:
                opener = build_opener(ProxyHandler({}))
                for _ in range(60):
                    if process.poll() is not None:
                        raise RuntimeError("Temporary mock agent exited")
                    try:
                        request(opener, port, token, "/stages", .25)
                        break
                    except (URLError, OSError, ValueError):
                        sleep(.05)
                else:
                    raise RuntimeError("Temporary mock agent did not become ready")
                result = sample(port, token, chats, turns, timeout, probe_control=bool(fixture_delay))
                body = {"case_id": "recovery-a", "case_token": "fixture-a", "turn": 1,
                        "language_hint": "en", "sim_time": "2026-12-10T09:00",
                        "text": "I need to talk to a human."}
                recovery_timeout = max(2, timeout)
                before = request(opener, port, token, "/message", recovery_timeout, body)
                try:
                    request(opener, port, token, "/message", recovery_timeout, body | {"case_token": "fixture-b"})
                    rejection = None
                except HTTPError as error:
                    rejection = error.code
                    error.close()
                after = request(opener, port, token, "/message", recovery_timeout, body)
                fallback = request(opener, port, token, "/message", recovery_timeout,
                                   body | {"case_id": "model-fallback", "case_token": "model-fixture",
                                           "model_available": False, "text": "I did not make this transfer."})
                result["post_burst_checks"] = {
                    "fresh_case_handover": "handover" in before,
                    "wrong_case_token_http": rejection, "identical_replay": after == before,
                    "model_unavailable_handover": "handover" in fallback,
                }
            finally:
                if process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        process.kill()
        result["agent_metrics_including_post_burst_checks"] = json.loads(metrics_file.read_text())
        return result



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chats", type=int, default=200)
    parser.add_argument("--turns", type=int, choices=(1, 2), default=2)
    parser.add_argument("--timeout", type=float, default=10)
    parser.add_argument("--fixture-delay", type=float, default=0, help="isolated slow-handler overload drill")
    args = parser.parse_args()
    limit = 240 if args.fixture_delay else 200
    if not 1 <= args.chats <= limit or not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error(f"require 1–{limit} chats and a positive finite timeout")
    if not 0 <= args.fixture_delay <= 2 or args.fixture_delay and args.chats < 40:
        parser.error("slow-handler drill requires at least 40 chats and a delay up to two seconds")
    print(json.dumps(run(args.chats, args.turns, args.timeout, args.fixture_delay), indent=2))


if __name__ == "__main__":
    main()
