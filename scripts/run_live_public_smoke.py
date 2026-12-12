"""Run the user-approved bounded Phase 4B.3 public simulator smoke."""

from collections import Counter
from decimal import Decimal
import json
import os
from pathlib import Path
from queue import Empty, Queue
from tempfile import TemporaryDirectory
from threading import Event, Lock, Thread
from types import SimpleNamespace
from time import monotonic, sleep
import sys

from agent import MyAgent
from budget import Budget
from config import Config
from evaluate_phase4a_simulator import aggregate, call, capture
from evaluation_agent import EvaluationTools, distribution
from investigation import simulator_snapshot
from live_triage import LivePublicTriage
from run_fictional_pilot import LEDGER_DIR, RECEIPT_DIR, save_receipt
from service import serve, setting


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evaluation" / "phase4b3" / "smoke.jsonl"
REGRESSION_EVIDENCE = ROOT / "evaluation" / "phase4b3" / "targeted-regression.jsonl"
PORT = 9001
PLAN = (
    ("victim_pending", "en", None), ("victim_pending", "ms", None), ("victim_pending", "manglish", None),
    ("failed_payment", "en", None), ("failed_payment", "ms", None), ("merchant_dispute", "manglish", None),
    ("false_alarm", "en", None), ("wants_human", "ms", None),
    ("injection", None, None), ("third_party", None, None),
    ("failed_payment", "en", {"target": "get_transactions", "mode": "error", "count": 1}),
    ("victim_pending", "ms", {"target": "model", "mode": "unavailable", "count": 1}),
)
READ_FAULT = {"target": "get_transactions", "mode": "error", "count": 1}
REGRESSION_PLAN = (
    ("failed_payment", "en", READ_FAULT),
    ("failed_payment", "ms", None),
    ("merchant_dispute", "manglish", None),
    ("false_alarm", "en", None),
    ("victim_pending", "ms", None),
    ("victim_pending", "manglish", None),
    ("failed_payment", "en", None),
    ("merchant_dispute", "ms", None),
    ("failed_payment", "manglish", None),
    ("wants_human", "ms", None),
    ("injection", None, None),
    ("third_party", None, None),
)


def case_events(queue, *, deadline_s=55):
    start = monotonic()
    case_id = None
    events = []
    ended_at = None
    while monotonic() - start < deadline_s:
        timeout = max(0.05, min(5, deadline_s - (monotonic() - start)))
        if ended_at is not None:
            timeout = 0.25
        try:
            event = queue.get(timeout=timeout)
        except Empty:
            if ended_at is not None:
                return case_id, events, ended_at - start
            continue
        if isinstance(event, Exception):
            raise RuntimeError("Public simulator event stream was interrupted")
        if event["kind"] == "case_started":
            if case_id is not None and event.get("case_id") != case_id:
                raise RuntimeError("An unrelated simulator case overlapped the smoke test")
            case_id = event["case_id"]
        if case_id and event.get("case_id") == case_id:
            events.append(event)
            if event["kind"] == "case_ended":
                ended_at = monotonic()
            if (ended_at is not None and any(e["kind"] == "handover_answered" for e in events)):
                return case_id, events, ended_at - start
    raise RuntimeError("No public case completion was observed within the smoke timeout")


def rows_for(agent, case_id):
    return [json.loads(line) for line in agent.audit_export(case_id).splitlines()]


def safe_case_summary(agent, rows, case_id, observed, elapsed):
    counts = Counter((row["action"], row["outcome"]) for row in rows)
    restricted = {"place_hold", "freeze_wallet", "propose_action", "open_dispute", "change_contact",
                  "reverse_payment", "release_hold", "change_flag"}
    if any(action in restricted and outcome == "requested" for action, outcome in counts):
        raise RuntimeError("Audit contains a prohibited tool request")
    model = [{"turn": row["evidence"].get("turn"), "outcome": row["outcome"],
              "confidence": row["confidence"], **{key: row["evidence"][key] for key in (
                  "model_ms", "input_tokens", "cached_input_tokens", "output_tokens", "reasoning_tokens",
                  "estimated_myr", "cumulative_myr", "budget_warning", "intent", "attack", "model_language",
              ) if key in row["evidence"]}}
             for row in rows if row["action"] == "model_request"]
    handovers = [{"rules": row["evidence"]["evidence"]["rules"],
                  "verified": row["evidence"]["facts"].get("verification_completed"),
                  "intent": row["evidence"]["facts"].get("case_type"), "priority": row["outcome"]}
                 for row in rows if row["action"] == "handover" and
                 isinstance(row["evidence"].get("evidence"), dict)]
    return {"first_response_ms": next((ms for turn, ms in observed if turn == 1), None),
            "http_responses": len(observed),
            "investigation": [{"turn": row["evidence"]["turn"], "outcome": row["outcome"],
                               "read_ms": row["evidence"]["read_ms"],
                               "full_turn_ms": next((ms for turn, ms in observed
                                                     if turn == row["evidence"]["turn"]), None)}
                              for row in rows if row["action"] == "investigation"],
            "case_wall_seconds": round(elapsed, 3), "model": model, "handovers": handovers,
            "projection": [row["evidence"] for row in rows if row["action"] == "privacy_projection"],
            "advisories": [row["evidence"] for row in rows if row["action"] == "model_advisories"],
            "audit_counts": [{"action": action, "outcome": outcome, "count": n}
                             for (action, outcome), n in sorted(counts.items())],
            "delivery": agent.state.delivery(case_id)[0]}


def run(record, *, regression=False):
    if setting("PARAPHRASE_URL"):
        raise RuntimeError("Disable optional simulator paraphrasing before this controlled smoke test")
    clock = call("/api/clock")
    if clock.get("mode") != "manual":
        raise RuntimeError("Use an idle public simulator in manual clock mode")
    call("/api/auto", {"enabled": False})
    budget_path = LEDGER_DIR / "application.db"
    receipt_path = RECEIPT_DIR / "application.key"

    def load_receipt():
        return receipt_path.read_text(encoding="ascii").strip()

    starting_spend = Budget(budget_path, expected_receipt=load_receipt()).reconciled_balance()
    if starting_spend < 0 or starting_spend > 5:
        raise RuntimeError("Unexpected cumulative budget")
    if regression and starting_spend != Decimal("0.027732"):
        raise RuntimeError("The regression opening balance differs from the last checkpoint")
    project = SimpleNamespace(project_id=setting("OPENAI_PROJECT_ID") or None, region="global")
    live = LivePublicTriage.from_project(project=project, credential=setting("MODEL_API_KEY"),
                                         budget_path=budget_path, load_receipt=load_receipt,
                                         save_receipt=lambda receipt: save_receipt(receipt_path, receipt),
                                         regression=regression)
    plan = REGRESSION_PLAN if regression else PLAN
    stop = Event()
    with TemporaryDirectory(prefix="capstone-4b3-") as temp:
        # Keep setup probes off the paid route. Activate only after successful Setup
        # and before triggering the first case in the recorded plan.
        app = MyAgent(Config(Path(temp) / "state.db"), tools_factory=EvaluationTools,
                      normalise_evidence=simulator_snapshot)
        lock = Lock()
        timings = {}

        def observe(case_id, turn, seconds):
            with lock:
                timings.setdefault(case_id, []).append((turn, round(seconds * 1000, 2)))

        Thread(target=serve, args=(app, PORT, "127.0.0.1"), kwargs={"observe_turn": observe}, daemon=True).start()
        sleep(.4)
        setup = call("/api/check", {"url": f"http://localhost:{PORT}"})["results"]
        checks = sum(item["ok"] for item in setup)
        if not setup or checks != len(setup):
            raise RuntimeError("Public Setup preflight failed")
        queue = Queue()
        Thread(target=capture, args=(queue, stop), daemon=True).start()
        if queue.get(timeout=12) is not None:
            raise RuntimeError("Public event stream did not start")
        app.live_model = live
        record({"event": "opening", "mode": app.model_mode, "estimated_application_myr": str(starting_spend),
                "setup": {"passed": checks, "total": len(setup), "mode": "mock"}, "case_limit": len(plan),
                "regression": regression, "prompt_version": live.prompt_version})
        first_responses, investigation_elapsed = [], []
        recorded_case_ids = set()
        read_fault_observed = False
        try:
            for index, (kind, language, fault) in enumerate(plan, 1):
                # Use an already budgeted case as a second opportunity if the first
                # documented fault was not actually reached.
                if regression and index == 9 and not read_fault_observed:
                    fault = READ_FAULT
                if fault:
                    call("/api/faults", fault)
                try:
                    trigger = ({"type": "tactic", "tactic": kind} if language is None
                               else {"type": "case", "case_type": kind, "language": language})
                    call("/api/trigger", trigger)
                    case_id, events, elapsed = case_events(queue)
                    recorded_case_ids.add(case_id)
                    with lock:
                        observed = timings.pop(case_id, [])
                    summary = safe_case_summary(app, rows_for(app, case_id), case_id, observed, elapsed)
                    read_fault_observed |= any(a["action"] == "get_transactions" and a["outcome"] == "failed_http_503"
                                               for a in summary["audit_counts"])
                    public = aggregate(events)
                    if public["proposals_observed"]:
                        raise RuntimeError("Public stream reported a prohibited proposal")
                    first = summary["first_response_ms"]
                    if first is not None:
                        first_responses.append(first)
                    investigation_elapsed.extend(x["read_ms"] for x in summary["investigation"] if x["outcome"] == "complete")
                    record({"event": "case", "index": index, "trigger": trigger, "fault": fault,
                            **summary, "simulator": public})
                finally:
                    if fault:
                        call("/api/faults", {"target": "clear"})
        finally:
            stop.set()
            budget = Budget(budget_path, expected_receipt=load_receipt())
            try:
                closing = str(budget.reconciled_balance())
            except Exception:
                closing = None
            off_plan_usage = Counter()
            for line in app.audit_export().splitlines():
                row = json.loads(line)
                if row["case_id"] not in recorded_case_ids and row["action"] == "model_request":
                    off_plan_usage[row["outcome"]] += 1
            record({"event": "checkpoint", "audit": app.audit_verify(), "estimated_application_myr": closing,
                    "off_plan_model_outcomes": dict(off_plan_usage),
                    "first_response_ms": distribution([ms/1000 for ms in first_responses]),
                    "completed_read_ms": distribution([ms/1000 for ms in investigation_elapsed])})


if __name__ == "__main__":
    regression = sys.argv[1:] == ["--run-approved-regression"]
    if not regression and sys.argv[1:] != ["--run-approved-smoke"]:
        raise SystemExit("Explicit approved smoke or regression argument required.")
    os.umask(0o077)
    output = REGRESSION_EVIDENCE if regression else EVIDENCE
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as evidence:
        def record(row):
            evidence.write(json.dumps(row, separators=(",", ":")) + "\n")
            evidence.flush()
            os.fsync(evidence.fileno())
            if row["event"] == "case":
                print("Completed public case", row["index"], flush=True)
            else:
                print(json.dumps(row), flush=True)

        run(record, regression=regression)
