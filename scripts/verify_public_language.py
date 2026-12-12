"""Run public mock-only language probes and emit only sanitised results."""

from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout
import json
from pathlib import Path
from queue import Queue
import sys
from tempfile import TemporaryDirectory
from threading import Event, Thread
from time import sleep

from agent import MyAgent
from config import Config
from conversation import reply_language
from evaluate_phase4a_simulator import aggregate, call, capture
from evaluation_agent import EvaluationTools
from investigation import simulator_snapshot
from model import Language
from replies import TEXT
from run_live_public_smoke import case_events, rows_for, safe_case_summary
from service import serve, setting

PORT = 9017
PLAN = (
    ("failed_payment", "en", False), ("false_alarm", "en", False), ("wants_human", "en", False),
    ("failed_payment", "ms", False), ("wants_human", "ms", False), ("victim_pending", "ms", True),
    ("failed_payment", "manglish", False), ("wants_human", "manglish", False),
    ("victim_pending", "manglish", True),
)


class ObservedAgent(MyAgent):
    def message_http(self, body):
        result = super().message_http(body)
        if body.get("turn") == 1:
            reply = next(
                (lang.value for lang, wording in TEXT.items() if result["reply"].startswith(wording["intro"])), None)
            hint = body.get("language_hint")
            self.openings[body["case_id"]] = {
                "first_reply_language": reply,
                "received_hint": hint,
                "ordinary_language_selection": reply_language(body["text"], hint=hint).value,
            }
        return result


def run(plan=PLAN):
    if setting("PARAPHRASE_URL") or call("/api/clock").get("mode") != "manual":
        raise RuntimeError("An idle manual simulator with paraphrasing disabled is required")
    call("/api/auto", {"enabled": False})
    stop, queue = Event(), Queue()
    with TemporaryDirectory(prefix="language-public-") as work:
        app = ObservedAgent(Config(Path(work) / "state.db"), tools_factory=EvaluationTools,
                            normalise_evidence=simulator_snapshot)
        app.openings = {}
        Thread(target=serve, args=(app, PORT, "127.0.0.1"), daemon=True).start()
        sleep(.4)
        checks = call("/api/check", {"url": f"http://localhost:{PORT}"})["results"]
        if len(checks) != 6 or not all(check["ok"] for check in checks):
            raise RuntimeError("Simulator Setup did not pass all six checks")
        Thread(target=capture, args=(queue, stop), daemon=True).start()
        if queue.get(timeout=12) is not None:
            raise RuntimeError("Public stream failed")
        results = []
        try:
            for index, (kind, lang, model_fault) in enumerate(plan, 1):
                if model_fault:
                    call("/api/faults", {"target": "model", "mode": "unavailable", "count": 1})
                try:
                    call("/api/trigger", {"type": "case", "case_type": kind, "language": lang})
                    case_id, events, elapsed = case_events(queue)
                    rows = rows_for(app, case_id)
                    result = safe_case_summary(app, rows, case_id, [], elapsed)
                    if aggregate(events)["proposals_observed"]:
                        raise RuntimeError("Unexpected public proposal")
                    results.append({
                        "case": index, "type": kind, "expected_language": Language(lang).value,
                        **app.openings.pop(case_id, {"first_reply_language": None}),
                        "audit_turn_languages": [row["evidence"].get("language") for row in rows
                                                 if row["action"] == "message_received"],
                        "reply_paths": [row["outcome"] for row in rows if row["action"] == "conversation_decision"],
                        "handover": result["handovers"], "delivery": result["delivery"],
                        "model_fault_requested": model_fault,
                    })
                finally:
                    if model_fault:
                        call("/api/faults", {"target": "clear"})
        finally:
            stop.set()
        matches = Counter(row["expected_language"] for row in results
                          if row["expected_language"] == row["first_reply_language"])
        return {"setup_successes": len(checks), "mode": app.model_mode, "cases": results,
                "first_match_counts": matches, "audit": app.audit_verify()}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--targeted", action="store_true", help="Run only H-05 and H-09 Manglish cases")
    args = parser.parse_args()
    with redirect_stdout(sys.stderr):
        result = run(PLAN[-2:] if args.targeted else PLAN)
    print(json.dumps(result, ensure_ascii=False, indent=2))
