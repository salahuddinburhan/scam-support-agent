"""Measure documented public simulator runs. Retain aggregate evidence only."""

from argparse import ArgumentParser
from collections import Counter
from datetime import datetime
import json
from pathlib import Path
from queue import Empty, Queue
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Event, Thread
from time import monotonic, sleep
from urllib.request import ProxyHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agent_skeleton"))
from service import setting
from evaluation_agent import distribution

SIM = "http://127.0.0.1:8100"
OPENER = build_opener(ProxyHandler({}))


def call(path, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    with OPENER.open(Request(SIM + path, data=data, headers={"Content-Type": "application/json"}),
                     timeout=20) as response:
        return json.load(response)


def capture(queue, stop):
    try:
        with OPENER.open(SIM + "/events/stream", timeout=120) as stream:
            queue.put(None)
            for line in stream:
                if stop.is_set():
                    break
                if line.startswith(b"data:"):
                    queue.put(json.loads(line[5:]))
    except (OSError, ValueError) as error:
        queue.put(error)


def aggregate(events):
    opened, answered, active = {}, {}, set()
    peak_active = 0
    ended = Counter()
    start_hours = Counter()
    for event in sorted(events, key=lambda item: item["seq"]):
        case = event.get("case_id")
        kind = event["kind"]
        if kind == "case_started":
            active.add(case)
            peak_active = max(peak_active, len(active))
            start_hours[stamp(event).hour] += 1
        elif kind == "case_ended":
            active.discard(case)
            ended[event["reason"]] += 1
        elif kind == "handover_created":
            opened[event["ticket_id"]] = event
        elif kind == "handover_answered":
            answered[event["ticket_id"]] = event
    priorities = {}
    for priority, target in [("P1", 5), ("P2", 30), ("P3", 240)]:
        tickets = [ticket for ticket, event in opened.items() if event["priority"] == priority]
        delay = [(stamp(answered[k]) - stamp(opened[k])).total_seconds() / 60
                 for k in tickets if k in answered]
        priorities[priority] = {"target_minutes": target, "opened": len(tickets), "answered": len(delay),
                               "unresolved": len(tickets) - len(delay),
                               "within_target": sum(v <= target for v in delay),
                               "response_sim_minutes": (distribution([v / 1000 for v in delay]))}
    deltas = [(stamp(event), event["seq"], 1) for event in opened.values()]
    deltas += [(stamp(event), event["seq"], -1) for k, event in answered.items() if k in opened]
    depth = peak = 0
    for _, _, step in sorted(deltas):
        depth += step
        peak = max(peak, depth)
    return {"cases_started": sum(e["kind"] == "case_started" for e in events),
            "simulated_start_hours": dict(start_hours),
            "cases_ended": dict(ended), "peak_open_simulator_cases": peak_active,
            "tickets": priorities, "peak_unanswered_tickets": peak,
            "proposals_observed": sum(e["kind"] == "proposal_created" for e in events)}


def stamp(event):
    return datetime.fromisoformat(event["sim_time"])


def run(payload, name, port, fault=None, contract_probe=False):
    with TemporaryDirectory(prefix="capstone-sim4a-") as folder:
        stop = Event()
        metrics = Path(folder, "aggregate.json")
        env = {"PYTHONPATH": str(ROOT / "agent_skeleton"), "SIM_URL": SIM, "SIM_TOKEN": setting("SIM_TOKEN")}
        if not env["SIM_TOKEN"]:
            raise RuntimeError("Local simulator authentication is missing")
        command = [sys.executable, str(ROOT / "scripts/evaluation_agent.py"), "--port", str(port),
                   "--metrics", str(metrics), "--simulator"]
        if contract_probe:
            command.append("--contract-probe")
        with subprocess.Popen(command, cwd=folder, env=env, stdout=subprocess.DEVNULL) as agent:
            try:
                sleep(.4)
                check = call("/api/check", {"url": f"http://localhost:{port}"})
                checks = sum(item["ok"] for item in check["results"])
                if checks != len(check["results"]):
                    raise RuntimeError(f"Setup returned {checks}/{len(check['results'])}")
                if fault:
                    call("/api/faults", fault)
                events = Queue()
                Thread(target=capture, args=(events, stop), daemon=True).start()
                ready = events.get(timeout=10)
                if ready is not None:
                    raise RuntimeError("Could not open public event stream")
                start = monotonic()
                launch = call("/api/trigger", payload)
                wanted_run = launch.get("run_id")
                started = []
                deadline = monotonic() + 110
                while monotonic() < deadline:
                    try:
                        event = events.get(timeout=1)
                    except Empty:
                        continue
                    if isinstance(event, Exception):
                        raise RuntimeError("Public event stream was interrupted") from event
                    started.append(event)
                    if event["kind"] == "run_finished" and (not wanted_run or event.get("run_id") == wanted_run):
                        break
                else:
                    raise RuntimeError("No public run_finished event")
                duration = monotonic() - start
                result = aggregate(started)
                result.update(name=name, documented_trigger=payload, setup_passed=checks,
                              actual_seconds=round(duration, 3),
                              completed_cases_per_second=round(sum(result["cases_ended"].values()) / duration, 2))
                if wanted_run and payload["type"] == "set":
                    public = call(f"/api/runs/{wanted_run}/results")["summary"]
                    result["public_agent_errors"] = public["agent_errors"]
                    result["public_reply_seconds"] = public["reply_seconds"]
            finally:
                stop.set()
                agent.terminate()
                agent.wait(timeout=10)
                if fault:
                    call("/api/faults", {"target": "clear"})
        result["agent"] = json.loads(metrics.read_text())
        return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=9001)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--contract-probe", action="store_true")
    args = parser.parse_args()
    if setting("PARAPHRASE_URL"):
        raise RuntimeError("Disable optional simulator paraphrasing before this mock-only evaluation")
    clock = call("/api/clock")
    if clock.get("mode") != "manual":
        raise RuntimeError("Use an idle public simulator in manual clock mode")
    call("/api/auto", {"enabled": False})
    if args.contract_probe:
        result = run({"type": "set", "set": "practice1", "concurrency": 10}, "published-contract",
                     args.port, contract_probe=True)
        args.out.write_text(json.dumps(result, indent=2) + "\n")
        print("Public contract probe completed", flush=True)
        return
    profiles = [
        ("public-practice1-20", {"type": "set", "set": "practice1", "concurrency": 20}, None),
        ("public-practice1-200", {"type": "set", "set": "practice1", "concurrency": 200}, None),
        ("recovery-with-read-fault", {"type": "set", "set": "practice1", "concurrency": 10},
         {"target": "get_transactions", "mode": "error", "count": 3}),
        ("day", {"type": "burst", "count": 16, "minutes": 10}, None),
        ("night", {"type": "night_burst", "count": 16, "minutes": 10}, None),
    ]
    results = []
    for name, payload, fault in profiles:
        if name == "day":
            now = datetime.fromisoformat(call("/api/clock")["sim_time"])
            advance = (9 * 60 - now.hour * 60 - now.minute) % (24 * 60)
            if advance:
                call("/api/clock", {"skip_minutes": advance})
        result = run(payload, name, args.port, fault)
        results.append(result)
        args.out.write_text(json.dumps(results, indent=2) + "\n")
        print(name, "cases", result["cases_started"], "peak open", result["peak_open_simulator_cases"],
              "peak agent", result["agent"]["peak_active_agent_cases"], flush=True)


if __name__ == "__main__":
    main()
