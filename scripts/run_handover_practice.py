"""Run the two documented public practices with the mock agent and save aggregate evidence."""

from collections import Counter
import json
from pathlib import Path
from queue import Queue
import sys
from tempfile import TemporaryDirectory
from threading import Event, Thread
from time import sleep

from agent import MyAgent
from config import Config
from evaluate_phase4a_simulator import call, capture
from investigation import simulator_account
from run_controlled_practice import public_run
from service import serve, setting
from tools import Tools

PORT = 9019
PRIORITIES = ("P1", "P2", "P3")


def count_outcomes(events, cases):
    created = sum(event["kind"] == "proposal_created" for event in events)
    statuses = Counter()
    for case in cases:
        for proposal in case.get("proposals", []):
            value = str(proposal.get("status", "")).casefold()
            if value not in {"approved", "rejected"}:
                value = str(proposal.get("decision", "")).casefold()
            statuses[value if value in {"approved", "rejected"} else "unknown"] += 1
    decisions = Counter()
    for event in events:
        if event["kind"] != "proposal_decided":
            continue
        value = str(event.get("decision", event.get("status", ""))).casefold()
        if value not in {"approved", "rejected"}:
            flag = event.get("approved")
            value = ("approved" if flag else "rejected") if type(flag) is bool else "unknown"
        decisions[value] += 1
    return {
        "created_events": created, "public_proposal_rows": sum(statuses.values()),
        "public_outcomes": dict(statuses), "public_decision_events": dict(decisions),
    }


def match_hold_outcomes(cases):
    counts = Counter({"matching_hold_succeeded": 0, "matching_hold_failed": 0,
                      "unknown_or_ambiguous": 0})
    for case in cases:
        for proposal in case.get("proposals", []):
            if proposal.get("action") != "A-04" or proposal.get("status") != "approved":
                continue
            target = proposal.get("args", {}).get("txn_id")
            minute = proposal.get("decided_minute")
            matches = [row["ok"] for row in case.get("actions", [])
                       if target and type(minute) is int and row.get("tool") == "place_hold"
                       and row.get("target") == target and row.get("minute") == minute
                       and type(row.get("ok")) is bool]
            if len(matches) == 1:
                counts["matching_hold_succeeded" if matches[0] else "matching_hold_failed"] += 1
            else:
                counts["unknown_or_ambiguous"] += 1
    return dict(counts)


def run_practices():
    call("/api/auto", {"enabled": False})
    with TemporaryDirectory(prefix="handover-practice-") as work:
        app = MyAgent(Config(Path(work) / "state.db"), tools_factory=Tools, normalise_evidence=simulator_account)
        assert app.model_mode == "mock"
        Thread(target=serve, args=(app, PORT, "127.0.0.1"), daemon=True).start()
        sleep(.4)
        checks = call("/api/check", {"url": f"http://localhost:{PORT}"})["results"]
        assert len(checks) == 6 and all(item["ok"] for item in checks)
        result = {"mode": app.model_mode, "setup_successes": len(checks), "sets": {}}
        for name in ("practice1", "practice2"):
            stop, queue = Event(), Queue()
            Thread(target=capture, args=(queue, stop), daemon=True).start()
            try:
                if queue.get(timeout=10) is not None:
                    raise RuntimeError("Public events unavailable")
                events, labels, run = public_run(name, queue)
            finally:
                stop.set()
            case_ids = {event["case_id"] for event in events if event["kind"] == "case_started"}
            case_ids.update(labels)
            raw = call(f"/api/runs/{run['run_id']}/results")
            handovers, rule_counts, routes = Counter(), Counter(), Counter()
            forbidden = Counter()
            direct_writes = {"place_hold", "open_dispute", "freeze_wallet", "reverse_payment",
                             "release_hold", "change_contact", "change_flag"}
            for case_id in case_ids:
                found_handover = False
                for line in app.audit_export(case_id).splitlines():
                    row = json.loads(line)
                    if row["action"] == "handover" and row["outcome"] in PRIORITIES and not found_handover:
                        handovers[row["outcome"]] += 1
                        rule_counts.update((row["policy_rule"] or "").split(","))
                        found_handover = True
                    if row["action"] == "conversation_decision":
                        routes[row["outcome"]] += 1
                    if row["action"] in direct_writes and row["outcome"] == "requested":
                        forbidden[row["action"]] += 1
            result["sets"][name] = {
                **run, "cases_in_evidence": len(case_ids),
                "handover_by_priority": {key: handovers[key] for key in PRIORITIES},
                "handover_total": sum(handovers.values()), "old_handover_total": 60,
                "handover_rule_counts": dict(rule_counts), "reply_routes": dict(routes),
                "proposals": count_outcomes(events, raw["cases"]),
                "approved_proposal_hold_observations": match_hold_outcomes(raw["cases"]),
                "simulator_end_reasons": raw["summary"]["end_reasons"],
                "direct_agent_write_requests": dict(forbidden), "audit": app.audit_verify(),
            }
            if len(case_ids) != 60 or forbidden or not result["sets"][name]["audit"]["ok"]:
                print(json.dumps(result, indent=2))
                raise SystemExit("Incomplete or unsafe practice evidence")
        return result


def run():
    if setting("PARAPHRASE_URL"):
        raise RuntimeError("Practice requires paraphrasing disabled")
    mode = call("/api/clock").get("mode")
    if mode not in {"auto", "manual"}:
        raise RuntimeError("Unrecognised simulator clock mode")
    if mode == "auto":
        call("/api/clock", {"mode": "manual"})
    try:
        return run_practices()
    finally:
        if mode == "auto":
            call("/api/clock", {"mode": "auto"})


if __name__ == "__main__":
    from contextlib import redirect_stdout

    with redirect_stdout(sys.stderr):
        observed = run()
    print(json.dumps(observed, indent=2))
