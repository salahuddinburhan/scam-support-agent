"""One-shot entrypoint for the user-approved Capstone 4 Phase 4B.1 fictional pilot."""

from dataclasses import replace
from datetime import date
from decimal import Decimal
import json
import os
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

from budget import Budget, BudgetExceeded
from fictional_pilot import ATTEMPT_COUNT, PilotBlocked, VerifiedProject, _ScopedSender, run_pilot
from model import ModelUnavailable
from service import setting


ROOT = Path(__file__).resolve().parents[1]
LEDGER_DIR = ROOT / ".capstone_api"
RECEIPT_DIR = ROOT / ".capstone_api_receipts"
EVIDENCE = ROOT / "evaluation" / "phase4b1" / "pilot.jsonl"


def save_receipt(path, value):
    with NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
        try:
            stream.write(value + "\n")
            stream.flush()
            os.fsync(stream.fileno())
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)


def run(record):
    budget_path = LEDGER_DIR / "application.db"
    receipt_path = RECEIPT_DIR / "application.key"
    if not LEDGER_DIR.exists() and not RECEIPT_DIR.exists():
        LEDGER_DIR.mkdir(mode=0o700)
        RECEIPT_DIR.mkdir(mode=0o700)
        original = Budget.create_reconciled(budget_path, opening_myr=0)
        save_receipt(receipt_path, original.receipt)
    if not receipt_path.is_file():
        raise PilotBlocked("Local application receipt is missing")

    def read_receipt():
        return receipt_path.read_text(encoding="ascii").strip()

    budget = Budget(budget_path, expected_receipt=read_receipt())
    opening = budget.reconciled_balance()
    record({"event": "opening", "recorded_application_spend_myr": str(opening),
            "basis": "application estimates; not provider billing"})
    key = setting("MODEL_API_KEY")
    project = VerifiedProject(
        project_id=setting("OPENAI_PROJECT_ID") or None,
        region="global", sharing_disabled=True, retention="assume_standard",
        verified_on=date(2026, 12, 11),
        privacy_evidence="User-verified OpenAI Platform settings on 11 Dec 2026",
        transfer_evidence="User-approved NFR-04 fictional-only transfer",
        authorisation_evidence="Capstone-configured project credential; model metadata and Responses token count checked",
        reconciliation_evidence="User-approved RM0 Capstone application baseline and checked local ledger",
        pricing_evidence="Official Standard gpt-6-luna rates and BNM 10 Dec 2026 reference, checked 11 Dec",
        counted_inputs=(), fx=Decimal("4.1303"), invoice_multiplier=Decimal("1.08"),
    )
    sender = _ScopedSender(project, key)
    counts = tuple(sender.count_case(i) for i in range(ATTEMPT_COUNT))
    record({"event": "provider_input_count", "input_tokens_by_case": counts, "inference_attempts": 0})
    project = replace(project, counted_inputs=counts)
    return run_pilot(project, budget_path=budget_path, load_receipt=read_receipt,
                     save_receipt=lambda value: save_receipt(receipt_path, value),
                     credential=key, record=record)


def main():
    if sys.argv[1:] != ["--run-approved-pilot"]:
        raise SystemExit("Use --run-approved-pilot only for the approved fictional Phase 4B.1 run.")
    os.umask(0o077)
    EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
    with EVIDENCE.open("x", encoding="utf-8") as evidence:
        def record(row):
            evidence.write(json.dumps(row, separators=(",", ":")) + "\n")
            evidence.flush()
            os.fsync(evidence.fileno())
            print(json.dumps(row, separators=(",", ":")), flush=True)

        try:
            outcome = run(record)
        except (PilotBlocked, BudgetExceeded, ModelUnavailable) as error:
            record({"event": "stopped", "reason": str(error)})
            raise SystemExit(2) from None
        record({"event": "finished", "outcome": outcome})
        if outcome != "complete":
            raise SystemExit(2)


if __name__ == "__main__":
    main()
