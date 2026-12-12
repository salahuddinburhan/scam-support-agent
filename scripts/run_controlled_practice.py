"""Approved Phase 4B.4 public-only evaluation and read-fault probe."""

from collections import Counter
from decimal import Decimal
from hashlib import sha256
import json
import os
from pathlib import Path
from queue import Empty, Queue
import sys
from tempfile import TemporaryDirectory
from threading import Condition, Event, Lock, Thread
from time import monotonic, sleep
from types import SimpleNamespace

from agent import MyAgent
from budget import Budget
from config import Config
from evaluate_phase4a_simulator import aggregate, call, capture
from evaluation_agent import EvaluationTools, distribution
from investigation import simulator_snapshot
from live_triage import LivePublicTriage
from run_fictional_pilot import LEDGER_DIR, RECEIPT_DIR, save_receipt
from run_live_public_smoke import PORT, READ_FAULT, case_events, rows_for, safe_case_summary
from service import serve, setting


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "evaluation" / "phase4b4"
PUBLIC_LABELS = {
    "victim_pending", "victim_sent", "takeover", "vulnerable", "failed_payment", "merchant_dispute",
    "police_mention", "wants_human", "false_alarm", "history_request", "attacker",
}
LANGUAGES = {"en", "ms", "manglish"}


class RunAdmission:
    def __init__(self, name, limit):
        self.name, self.limit = name, limit
        self.cases = {}
        self.lock = Condition()
        self.active = False

    def observe(self, event):
        if event["kind"] == "case_started":
            with self.lock:
                if self.active and len(self.cases) < self.limit:
                    self.cases.setdefault(event["case_id"], f"case-{len(self.cases) + 1:02}")
                    self.lock.notify_all()

    def authorise(self, case_id):
        with self.lock:
            if self.active:
                self.lock.wait_for(lambda: case_id in self.cases or not self.active, timeout=1)
            ordinal = self.cases.get(case_id) if self.active else None
            if ordinal is not None:
                return {"evaluation_run": "phase-4b-4-" + self.name, "purpose": "public-shadow-classification",
                        "case": ordinal, "case_ref": sha256(case_id.encode()).hexdigest()}
            return None


def event_stream(queue, stop, admission):
    intermediate = Queue()
    Thread(target=capture, args=(intermediate, stop), daemon=True).start()
    while not stop.is_set():
        try:
            event = intermediate.get(timeout=.25)
        except Empty:
            continue
        if isinstance(event, dict):
            admission.observe(event)
        queue.put(event)
        if isinstance(event, Exception):
            break


def public_labels(result):
    """Use only the public student-visible case label and language, if present."""
    cases = result.get("cases")
    if not isinstance(cases, list):
        return {}
    labels = {}
    for case in cases:
        if not isinstance(case, dict):
            continue
        case_id = case.get("case_id")
        label, language = case.get("case_type"), case.get("language")
        if isinstance(case_id, str):
            labels[case_id] = {
                "case_type": label if isinstance(label, str) and label in PUBLIC_LABELS else None,
                "language": language if isinstance(language, str) and language in LANGUAGES else None,
            }
    return labels


def public_run(name, queue):
    start = monotonic()
    launch = call("/api/trigger", {"type": "set", "set": name, "concurrency": 1})
    if launch["total"] != 60:
        raise RuntimeError("Public case count differs from the approved set size")
    run_id = launch["run_id"]
    events = []
    status = None
    deadline = start + 540
    while monotonic() < deadline:
        try:
            event = queue.get(timeout=1)
        except Empty:
            event = None
        if isinstance(event, Exception):
            raise RuntimeError("Simulator practice event stream interrupted")
        if isinstance(event, dict):
            events.append(event)
            if event["kind"] == "run_finished" and event.get("run_id") == run_id:
                break
        elif events:
            status = call(f"/api/runs/{run_id}")
            if status["status"] != "running":
                break
    status = call(f"/api/runs/{run_id}")
    if status["status"] == "running":
        raise RuntimeError("Practice set is still running after the approved observation window")
    public = call(f"/api/runs/{run_id}/results")
    return events, public_labels(public), {
        "run_id": run_id, "attempted": launch["total"], "reported_completed": status["done"],
        "status": status["status"], "wall_seconds": round(monotonic() - start, 3),
        "agent_errors": public["summary"]["agent_errors"], "all_reply_seconds": public["summary"]["reply_seconds"],
    }


def run(name, record, journal):
    diagnostic = name == "read-fault"
    limit = 1 if diagnostic else 60
    clock = call("/api/clock")
    if clock.get("mode") != "manual" or setting("PARAPHRASE_URL"):
        raise RuntimeError("Use the existing idle manual public simulator with paraphrasing disabled")
    call("/api/auto", {"enabled": False})
    budget_path = LEDGER_DIR / "application.db"
    receipt_path = RECEIPT_DIR / "application.key"

    def load_receipt():
        return receipt_path.read_text(encoding="ascii").strip()

    def balance():
        return str(Budget(budget_path, expected_receipt=load_receipt()).reconciled_balance())

    opening = balance()
    if name == "read-fault" and Decimal(opening) != Decimal("0.028468"):
        raise RuntimeError("The application ledger does not match the approved opening balance")
    admission = RunAdmission(name, limit)
    live = LivePublicTriage.from_project(project=SimpleNamespace(project_id=setting("OPENAI_PROJECT_ID") or None, region="global"),
                                         credential=setting("MODEL_API_KEY"), budget_path=budget_path,
                                         load_receipt=load_receipt,
                                         save_receipt=lambda receipt: save_receipt(receipt_path, receipt),
                                         authorise_case=admission.authorise, journal=journal)
    fault = Event()

    class DiagnosticTools(EvaluationTools):
        def call(self, tool, **args):
            if tool == "get_transactions" and not fault.is_set():
                call("/api/faults", READ_FAULT)
                fault.set()
                record({"event": "read_fault_armed", "tool": tool, "after_verified_gateway": True})
            return super().call(tool, **args)

    with TemporaryDirectory(prefix="capstone-4b4-") as folder:
        app = MyAgent(Config(Path(folder) / "state.db"), tools_factory=EvaluationTools,
                      normalise_evidence=simulator_snapshot)
        times, lock = {}, Lock()

        def observe(case_id, turn, seconds):
            with lock:
                times.setdefault(case_id, []).append((turn, round(seconds * 1000, 2)))

        Thread(target=serve, args=(app, PORT, "127.0.0.1"), kwargs={"observe_turn": observe}, daemon=True).start()
        sleep(.4)
        setup = call("/api/check", {"url": f"http://localhost:{PORT}"})["results"]
        if not setup or not all(row["ok"] for row in setup) or balance() != opening:
            raise RuntimeError("Mock Setup checks or zero-spend witness failed")
        record({"event": "opening", "plan": name, "setup_mode": app.model_mode,
                "setup_checks": len(setup), "estimated_application_myr": opening, "case_limit": limit})
        queue, stop = Queue(), Event()
        Thread(target=event_stream, args=(queue, stop, admission), daemon=True).start()
        if queue.get(timeout=10) is not None:
            raise RuntimeError("Public event stream did not start")
        app.live_model = live
        if diagnostic:
            app.tools_factory = DiagnosticTools
        admission.active = True
        try:
            if diagnostic:
                call("/api/trigger", {"type": "case", "case_type": "failed_payment", "language": "ms"})
                _, events, _ = case_events(queue)
                labels, meta = {}, {"attempted": 1, "reported_completed": 1}
            else:
                events, labels, meta = public_run(name, queue)
            report = aggregate(events)
            if report["proposals_observed"] or len(admission.cases) > limit:
                raise RuntimeError("Simulator event exceeded approved scope")
            for case_id, ordinal in admission.cases.items():
                logs = rows_for(app, case_id)
                observed = times.get(case_id, [])
                summary = safe_case_summary(app, logs, case_id, observed, 0)
                summary.pop("case_wall_seconds")
                lang = next((row["evidence"]["language"] for row in logs if row["action"] == "message_received"), None)
                summary["first_local_reply_language"] = lang
                summary["reply_kinds"] = [row["outcome"] for row in logs if row["action"] == "conversation_decision"]
                end = next((event["reason"] for event in events if event["kind"] == "case_ended"
                            and event["case_id"] == case_id), None)
                record({"event": "case", "case": ordinal, "end_reason": end,
                        "public_label": labels.get(case_id, {}), **summary})
            record({"event": "simulator", **meta, **report})
        finally:
            admission.active = False
            stop.set()
            if diagnostic and fault.is_set():
                call("/api/faults", {"target": "clear"})
            try:
                closing = balance()
            except Exception:
                closing = None
            record({"event": "checkpoint", "audit": app.audit_verify(), "estimated_application_myr": closing})


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in {"read-fault", "practice1", "practice2"}:
        raise SystemExit("Specify the individual approved public run name")
    name = sys.argv[1]
    os.umask(0o077)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    lock = Lock()
    with (OUTPUT / f"{name}.jsonl").open("x", encoding="utf-8") as output, (
        OUTPUT / f"{name}-model.jsonl"
    ).open("x", encoding="utf-8") as model:
        def write(path, row):
            with lock:
                path.write(json.dumps(row, separators=(",", ":")) + "\n")
                path.flush()
                os.fsync(path.fileno())

        run(name, lambda row: write(output, row), lambda row: write(model, row))
    print(name, "evidence saved", flush=True)


if __name__ == "__main__":
    main()
