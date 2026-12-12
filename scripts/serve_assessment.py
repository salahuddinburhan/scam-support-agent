"""Serve the authorised assessor's normal /message contract on a separate loopback listener."""

from argparse import ArgumentParser
from decimal import Decimal
from functools import partial
from hashlib import sha256
from hmac import compare_digest
import json
import os
import re
from types import SimpleNamespace

from agent import MyAgent
from config import Config
from fictional_pilot import ASSESSED_RESERVE, PilotBlocked, _ScopedSender
from investigation import simulator_account
from live_triage import LivePublicTriage
from model import ModelUnavailable
from scripts.run_fictional_pilot import LEDGER_DIR, RECEIPT_DIR, save_receipt
from service import serve, setting
from tools import Tools


class AssessmentTriage(LivePublicTriage):
    mode = "live-assessment-shadow"
    planned_scope = ("assessment-", 150, ASSESSED_RESERVE)
    # This run uses the assessment allocation itself. The application ceiling and
    # the per-attempt conservative reservation still apply.
    assessed_run_reserve = Decimal(0)
    planned_timeout = 6

    def __init__(self, *, run_id, journal, **kwargs):
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", run_id) or not callable(journal):
            raise ValueError("Assessment requires a valid operator run ID and durable journal")
        run_ref = sha256(run_id.encode()).hexdigest()

        def admission(case_id):
            # The dedicated assessor token at ingress is the boundary. These are
            # local audit references, not simulator fields or an answer manifest.
            return {"evaluation_run": run_ref, "purpose": "assessment-shadow-classification",
                    "case_ref": sha256(case_id.encode()).hexdigest()}

        super().__init__(authorise_case=admission, journal=journal, **kwargs)


def append_event(path, event):
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "a", encoding="utf-8") as stream:
        stream.write(json.dumps(event, separators=(",", ":")) + "\n")
        stream.flush()
        os.fsync(stream.fileno())
    if event.get("budget_warning") is True:
        print("API budget warning: cumulative application estimate has reached RM4.", flush=True)


def bind_run(directory, run_id):
    binding = directory / "run-id"
    try:
        with binding.open("x", encoding="ascii") as stream:
            stream.write(run_id + "\n")
            stream.flush()
            os.fsync(stream.fileno())
    except FileExistsError:
        if binding.read_text(encoding="ascii").strip() != run_id:
            raise ValueError("This ledger is already bound to a different official run") from None


def serve_assessment(run_id, *, approval, port):
    if approval != "approve paid run":
        raise ValueError("Paid dispatch has not been approved")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", run_id):
        raise ValueError("Supply a stable assessment run ID")
    if not 1 <= port <= 65535 or port == int(setting("AGENT_PORT", "9000")):
        raise ValueError("Use a separate assessment port")
    token = setting("ASSESSMENT_SIM_TOKEN")
    practice_token = setting("SIM_TOKEN", "practice-token")
    if (not re.fullmatch(r"[A-Za-z0-9_-]{32,256}", token)
            or compare_digest(token.encode(), practice_token.encode())):
        raise ValueError("An assessor-scoped simulator token distinct from the practice token is required")
    simulator = setting("ASSESSMENT_SIM_URL")
    if not simulator or setting("PARAPHRASE_URL"):
        raise ValueError("Use the assessor-approved local simulator with paraphrasing disabled")
    factory = partial(Tools, base=simulator)
    factory(token)  # Validate the local origin without making any tool request.

    receipt_path = RECEIPT_DIR / "application.key"
    run_dir = LEDGER_DIR / "assessment"
    triage = AssessmentTriage(
        run_id=run_id, journal=partial(append_event, run_dir / "model-events.jsonl"),
        sender=assessment_sender(), budget_path=LEDGER_DIR / "application.db",
        load_receipt=lambda: receipt_path.read_text(encoding="ascii").strip(),
        save_receipt=lambda receipt: save_receipt(receipt_path, receipt),
    )
    run_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    bind_run(run_dir, run_id)
    app = MyAgent(Config(run_dir / "agent-state.db"), live_model=triage, tools_factory=factory,
                  normalise_evidence=simulator_account)
    if any(entry["stage"] != "shadow" for entry in app.stages().values()):
        raise ValueError("Assessment requires all actions in Shadow")
    append_event(run_dir / "model-events.jsonl",
                 {"event": "launcher_start", "mode": app.model_mode, "model": triage.version})
    print(f"Mode: {app.model_mode}", flush=True)
    serve(app, port, "127.0.0.1", sim_token=token)


def assessment_sender():
    project = SimpleNamespace(project_id=setting("OPENAI_PROJECT_ID") or None, region="global")
    return _ScopedSender(project, setting("MODEL_API_KEY"))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--approval", required=True)
    parser.add_argument("--port", type=int, default=9018)
    args = parser.parse_args()
    try:
        serve_assessment(args.run_id, approval=args.approval, port=args.port)
    except (OSError, ValueError, ModelUnavailable, PilotBlocked) as error:
        # Configuration failures must never echo environment values or key material.
        parser.exit(1, f"Assessment launcher stopped ({type(error).__name__}). Check the documented prerequisites.\n")
