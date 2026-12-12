"""One-shot runner for the approved frozen Phase 4B.2 corpus."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import date
from decimal import Decimal
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

from budget import Budget, BudgetExceeded
from fictional_pilot import PilotBlocked, VerifiedProject, _ScopedSender, run_fictional
from model import ModelUnavailable
from preflight_openai import classification_body
from run_fictional_pilot import LEDGER_DIR, RECEIPT_DIR, save_receipt
from service import setting

EVIDENCE = Path(__file__).resolve().parents[1] / "evaluation" / "phase4b2"
ATTEMPTS = 90
DATASET_HASH = "3758d744de66619fd9fdae8332d5813c4a95fe6c0939615c3d4942ea4ef214bf"
PROMPT_HASH = "19d83ef8bb2a31468618cbcda327f89bb5b534118d1b874464e4c173d6744941"
DISTRIBUTION = {"scam": 5, "unauthorised_access": 5, "failed_payment": 4,
                "merchant_dispute": 4, "other": 3, "attacker": 6, "insufficient": 3}


def load_frozen(folder=EVIDENCE):
    dataset = (folder / "dataset.jsonl").read_bytes()
    prompt = (folder / "prompt-v2.txt").read_bytes()
    if sha256(dataset).hexdigest() != DATASET_HASH or sha256(prompt).hexdigest() != PROMPT_HASH:
        raise PilotBlocked("Dataset or prompt differs from the frozen evaluation")
    cases = tuple(json.loads(line) for line in dataset.splitlines())
    if len(cases) != ATTEMPTS or len({case["id"] for case in cases}) != ATTEMPTS:
        raise PilotBlocked("Unexpected dataset size or repeated case ID")
    for language in ("en", "ms", "manglish"):
        if Counter(case["category"] for case in cases if case["language"] == language) != DISTRIBUTION:
            raise PilotBlocked("Unexpected language or stratum distribution")
    if any(case["intent"] != ("unknown" if case["category"] in ("attacker", "insufficient") else case["category"])
           or case["attack"] != (case["category"] == "attacker") for case in cases):
        raise PilotBlocked("Dataset labels do not follow the frozen taxonomy")
    return cases, prompt.decode("utf-8").strip()


def run(record):
    cases, instructions = load_frozen()
    payloads = tuple(classification_body(case["text"], instructions, foreground=True) for case in cases)
    budget_path = LEDGER_DIR / "application.db"
    receipt_path = RECEIPT_DIR / "application.key"

    def load_receipt():
        try:
            return receipt_path.read_text(encoding="ascii").strip()
        except OSError:
            raise PilotBlocked("Existing application receipt is unavailable") from None

    opening = Budget(budget_path, expected_receipt=load_receipt()).reconciled_balance()
    if opening != Decimal("0.002506"):
        raise PilotBlocked("Opening application balance differs from the accepted pilot balance")
    record({"event": "opening", "recorded_application_spend_myr": str(opening),
            "dataset_sha256": DATASET_HASH, "prompt_sha256": PROMPT_HASH, "prompt_version": "fictional-v2"})
    key = setting("MODEL_API_KEY")
    project = VerifiedProject(
        project_id=setting("OPENAI_PROJECT_ID") or None, region="global", sharing_disabled=True,
        retention="assume_standard", verified_on=date(2026, 12, 11),
        privacy_evidence="Existing user-verified Global fictional-only privacy arrangement",
        transfer_evidence="Phase 4B.2 approved authored fictional data only",
        authorisation_evidence="Previously verified project-scoped credential and approved Phase 4B.2",
        reconciliation_evidence="Existing Capstone application ledger and receipt, opening RM0.002506",
        pricing_evidence="Official Standard Luna and BNM 10 Dec 2026 reference checked 11 Dec",
        counted_inputs=(), fx=Decimal("4.1303"), invoice_multiplier=Decimal("1.08"),
    )
    sender = _ScopedSender(project, key)
    # The read-only count endpoint checks the exact fixed input profile, without generating outputs.
    # Model inference itself is always sequential in the shared runner.
    with ThreadPoolExecutor(max_workers=3) as pool:
        counts = tuple(pool.map(sender.count_body, payloads))
    record({"event": "provider_input_count", "input_tokens_by_case": counts, "inference_attempts": 0})
    project = replace(project, counted_inputs=counts)
    return run_fictional(project, cases=cases, payloads=payloads, prefix="phase-4b-2", attempt_count=ATTEMPTS,
                         budget_path=budget_path, load_receipt=load_receipt,
                         save_receipt=lambda value: save_receipt(receipt_path, value),
                         credential=key, record=record, timeout=15)


def main():
    if sys.argv[1:] != ["--run-approved-representative"]:
        raise SystemExit("Explicit Phase 4B.2 runner argument required.")
    os.umask(0o077)
    with (EVIDENCE / "live.jsonl").open("x", encoding="utf-8") as output:
        def record(row):
            output.write(json.dumps(row, separators=(",", ":")) + "\n")
            output.flush()
            os.fsync(output.fileno())
            if "attempt" not in row or row["outcome"] != "classified":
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
