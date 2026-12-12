"""Four public mock Shadow runs, with a temporary A-04 solo-confidence probe."""

from collections import Counter, defaultdict
from contextlib import redirect_stdout
from datetime import datetime
from decimal import Decimal
import json
from pathlib import Path
from queue import Queue
from statistics import median
import sys
from tempfile import TemporaryDirectory
from threading import Event, Thread
from time import sleep

from agent import MyAgent
from config import Config
from evaluate_phase4a_simulator import aggregate, call, capture, stamp
from investigation import simulator_account
from policy_engine import Policy
from run_controlled_practice import public_run
from run_handover_practice import count_outcomes, match_hold_outcomes
from service import serve, setting
from tools import Tools

PORT = 9019
READS = {"get_profile", "get_transactions", "get_devices", "get_prior_cases", "get_open_alerts", "get_payee_risk"}


class ExperimentPolicy(Policy):
    def __init__(self, threshold):
        super().__init__()
        self.threshold = Decimal(threshold)
        self.a04_confidence = Counter()
        self.a04_gate = Counter()

    def shadow_candidate(self, action, **context):
        candidate = super().shadow_candidate(action, **context)
        if action == "A-04":
            confidence = Decimal(str(context["confidence"]))
            self.a04_confidence[str(confidence)] += 1
            self.a04_gate["pass" if confidence >= self.threshold else "below"] += 1
        return candidate


def minutes(start, end):
    return (end - start).total_seconds() / 60


def summarise(values):
    return {"n": len(values), "median_minutes": round(median(values), 6) if values else None}


def timed_audit(rows, first, timing):
    if first is not None:
        timing["first_reply_wall"].append(first / 60)
    starts, reads = {}, defaultdict(list)
    challenges = {"facts", "clarify", "clarify_payment", "clarify_several", "confirm_payment"}
    for row in rows:
        action, result = row["action"], row["outcome"]
        info = row["evidence"]
        moment = datetime.fromisoformat(row["time"]) if row.get("time") else None
        if action == "conversation_decision" and result in challenges:
            starts["clarification"] = moment
        if action == "message_received" and starts.get("clarification") is not None:
            timing["clarification_wait_sim"].append(minutes(starts.pop("clarification"), moment))
        if action == "start_verification" and result == "returned":
            starts["verification"] = moment
        if action == "check_verification" and result == "returned" and starts.get("verification") is not None:
            timing["verification_to_first_result_sim"].append(minutes(starts.pop("verification"), moment))
        if action in READS and result == "requested":
            starts[action, info.get("turn")] = info.get("elapsed_ms")
        if action in READS and result == "returned":
            start = starts.get((action, info.get("turn")))
            end = info.get("elapsed_ms")
            if type(start) in (float, int) and type(end) in (float, int):
                reads[info.get("turn")].append((end - start) / 60000)
    for times in reads.values():
        if len(times) >= 5:
            timing["completed_masked_read_tool_time_wall"].append(sum(times))


def measure(app, events, labels, run, first):
    raw = call(f"/api/runs/{run['run_id']}/results")
    case_ids = set(labels) | {row["case_id"] for row in events if row["kind"] == "case_started"}
    assert len(case_ids) == run["reported_completed"] == 60 and run["status"] == "finished"
    language = defaultdict(Counter)
    priorities, night_priorities = Counter(), Counter()
    timing = defaultdict(list)
    opened, responded = {}, {}
    started = {}
    human_cases = set()
    phases = ("first_reply_wall", "clarification_wait_sim", "verification_to_first_result_sim",
              "completed_masked_read_tool_time_wall", "chat_to_handover_sim", "chat_to_resolved_sim",
              "handover_wait_day_sim", "handover_wait_night_sim", "proposal_wait_sim")
    for key in phases:
        timing[key]
    for event in events:
        kind, case = event["kind"], event.get("case_id")
        if case not in case_ids:
            continue
        if kind == "case_started":
            started[case] = stamp(event)
        elif kind == "case_ended" and case in started and event.get("reason") in {"resolved", "handed_over"}:
            key = "chat_to_resolved_sim" if event["reason"] == "resolved" else "chat_to_handover_sim"
            timing[key].append(minutes(started[case], stamp(event)))
            language[labels.get(case, {}).get("language") or "unknown"][event["reason"]] += 1
        elif kind == "handover_created":
            opened[event["ticket_id"]] = event
        elif kind == "handover_answered":
            responded[event["ticket_id"]] = event
            human_cases.add(case)
        elif kind == "proposal_decided":
            human_cases.add(case)
    for key, item in opened.items():
        night = stamp(item).hour >= 20 or stamp(item).hour < 8
        if night:
            night_priorities[item["priority"]] += 1
        if key in responded:
            shift = "night" if night else "day"
            timing[f"handover_wait_{shift}_sim"].append(minutes(stamp(item), stamp(responded[key])))

    confidence = Counter()
    for case in case_ids:
        rows = [json.loads(line) for line in app.audit_export(case).splitlines()]
        lang = labels.get(case, {}).get("language") or "unknown"
        metrics = language[lang]
        metrics["cases"] += 1
        first_turn = next((row for row in rows if row["action"] == "message_received"), None)
        if first_turn:
            metrics["first_reply_language_match"] += first_turn["evidence"].get("language") == lang
        actual_handover = next((row for row in rows if row["action"] == "handover"), None)
        if actual_handover:
            priorities[actual_handover["outcome"]] += 1
            metrics["agent_handover"] += 1
        for row in rows:
            if row["action"] in {"policy_check", "handover"} and row["confidence"] is not None:
                confidence[str(row["confidence"])] += 1
            if row["action"] == "proposal" and row["outcome"] == "confirmed":
                metrics["confirmed_proposals"] += 1
        timed_audit(rows, first.get(case), timing)
    for row in raw["cases"]:
        for proposal in row.get("proposals", []):
            if type(proposal.get("created_minute")) is int and type(proposal.get("decided_minute")) is int:
                timing["proposal_wait_sim"].append(proposal["decided_minute"] - proposal["created_minute"])
    staff = aggregate(events)
    return {
        **run, "cases_with_public_intent_label": sum(bool(v["case_type"]) for v in labels.values()),
        "ends": raw["summary"]["end_reasons"], "agent_handovers": dict(priorities),
        "night_tickets": dict(night_priorities), "workload": staff["tickets"],
        "peak_unanswered_tickets": staff["peak_unanswered_tickets"],
        "cases_observed_human_handled": len(human_cases),
        "a9_modelled_human_case_cost_myr": 12 * len(human_cases),
        "a9_total_myr": None, "genuine_victims_protected_in_time": None, "wrongful_holds": None,
        "proposals": count_outcomes(events, raw["cases"]),
        "approved_proposal_hold_observations": match_hold_outcomes(raw["cases"]),
        "language": {key: dict(value) for key, value in language.items()},
        "audited_decision_confidence": dict(confidence),
        "a04_policy_check_confidence": dict(app.engine.a04_confidence),
        "a04_solo_confidence_gate_only": dict(app.engine.a04_gate),
        "timings": {key: summarise(values) for key, values in timing.items()}, "audit": app.audit_verify(),
    }


def repeat(name, cutoff):
    stop, queue = Event(), Queue()
    first = {}
    with TemporaryDirectory(prefix="cr001-public-") as work:
        # One server process per arm avoids stale state or a reused agent address.
        app = MyAgent(Config(Path(work) / "state.db"), tools_factory=Tools, normalise_evidence=simulator_account)
        app.engine = ExperimentPolicy(cutoff)
        assert app.model_mode == "mock" and all(item["stage"] == "shadow" for item in app.stages().values())

        def observe(case, turn, seconds):
            if turn == 1:
                first.setdefault(case, seconds)

        Thread(target=serve, args=(app, PORT, "127.0.0.1"), kwargs={"observe_turn": observe}, daemon=True).start()
        sleep(.4)
        checks = call("/api/check", {"url": f"http://localhost:{PORT}"})["results"]
        assert len(checks) == 6 and all(row["ok"] for row in checks)
        Thread(target=capture, args=(queue, stop), daemon=True).start()
        try:
            if queue.get(timeout=10) is not None:
                raise RuntimeError("Public events unavailable")
            events, labels, run = public_run(name, queue)
            return dict(threshold=cutoff, set=name, setup_passed=6, **measure(app, events, labels, run, first))
        finally:
            stop.set()


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in {"practice1", "practice2"} or sys.argv[2] not in {"0.85", "0.80"}:
        raise SystemExit("Usage: run_cr001_practice.py practice1|practice2 0.85|0.80")
    if setting("PARAPHRASE_URL") or call("/api/clock").get("mode") != "manual":
        raise SystemExit("Use the documented manual practice clock with paraphrasing disabled")
    with redirect_stdout(sys.stderr):
        result = repeat(*sys.argv[1:])
    print(json.dumps(result, indent=2))
