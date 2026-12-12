"""Opt-in Luna triage for the bounded public-simulator smoke profile."""

from dataclasses import asdict
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from threading import Lock
from time import monotonic

from budget import Budget, BudgetExceeded, UNIT, estimate_myr
from fictional_pilot import ASSESSED_RESERVE, _ScopedSender
from model import ModelUnavailable, Signal
from preflight_openai import (INPUT_BUDGET, MODEL, OUTPUT_LIMIT, PER_ATTEMPT_BOUND, classification_body,
                              parse_envelope, parse_interpretation)
from privacy import PublicIssue


PHASE_PREFIX = "phase-4b-3-"
MODEL_MODE = "live-public-shadow"
PROMPT_VERSION = "fictional-v2/closed-projection-v2"
PROMPT_SHA256 = "19d83ef8bb2a31468618cbcda327f89bb5b534118d1b874464e4c173d6744941"


class LivePublicTriage:
    """A typed classification boundary, without tools or access to raw conversation text."""

    version = MODEL
    prompt_version = PROMPT_VERSION
    mode = MODEL_MODE
    planned_scope = ("phase-4b-4-", 121, Decimal("0.50"))
    assessed_run_reserve = ASSESSED_RESERVE
    planned_timeout = 15

    def __init__(self, *, sender, budget_path, load_receipt, save_receipt, regression=False,
                 authorise_case=None, journal=None):
        prompt_file = Path(__file__).resolve().parents[1] / "evaluation" / "phase4b2" / "prompt-v2.txt"
        prompt = prompt_file.read_bytes()
        if sha256(prompt).hexdigest() != PROMPT_SHA256:
            raise ModelUnavailable("Evaluated V2 prompt is unavailable")
        self.instructions = prompt.decode("utf-8").strip()
        self.sender = sender
        self.budget_path = budget_path
        self.load_receipt = load_receipt
        self.save_receipt = save_receipt
        self.scope = ("phase-4b-3r-", 12, Decimal("0.10")) if regression else (PHASE_PREFIX, 12, Decimal("0.25"))
        if (authorise_case is None) != (journal is None):
            raise ValueError("Planned inference requires both admission and durable trace")
        self.authorise_case = authorise_case
        self.journal = journal
        if authorise_case is not None:
            self.scope = self.planned_scope
        self.serial = Lock()
        Budget(budget_path, expected_receipt=load_receipt()).reconciled_balance()

    @classmethod
    def from_project(cls, *, project, credential, budget_path, load_receipt, save_receipt, regression=False,
                     authorise_case=None, journal=None):
        return cls(sender=_ScopedSender(project, credential), budget_path=budget_path,
                   load_receipt=load_receipt, save_receipt=save_receipt, regression=regression,
                   authorise_case=authorise_case, journal=journal)

    def classify(self, issue, *, case_ref, audit, report_usage=None):
        if type(issue) is not PublicIssue:
            raise ModelUnavailable("Cloud classification requires a closed projection")
        try:
            payload = classification_body(issue.render(), self.instructions, foreground=True)
        except (TypeError, ValueError):
            raise ModelUnavailable("Invalid public issue projection") from None
        provenance = self.authorise_case(case_ref) if self.authorise_case is not None else None
        if self.authorise_case is not None and not provenance:
            self.journal({"event": "off_plan_blocked", "case_ref": sha256(case_ref.encode()).hexdigest()})
            audit("model_request", "off_plan_blocked")
            raise ModelUnavailable("The case is outside the authorised evaluation")
        attempt = self.scope[0] + sha256((str(provenance) + ":" + case_ref if provenance else case_ref).encode()).hexdigest()
        with self.serial:
            return self._dispatch(payload, attempt, audit, provenance, report_usage)

    def _dispatch(self, payload, attempt, audit, provenance, report_usage):
        started = monotonic()
        trace = {"attempt": attempt, **(provenance or {})}
        usage = None
        try:
            budget = Budget(self.budget_path, expected_receipt=self.load_receipt())
            budget.reconciled_balance()
            budget.reserve(attempt, PER_ATTEMPT_BOUND, UNIT, self.assessed_run_reserve, scope=self.scope)
            self._checkpoint(budget)
            if self.journal is not None:
                self.journal({"event": "dispatch_reserved", **trace})
        except (OSError, ValueError, BudgetExceeded):
            audit("model_request", "budget_blocked")
            raise ModelUnavailable("Live budget unavailable") from None
        try:
            audit("model_request", "reserved")
            timeout = self.planned_timeout if provenance else 6
            envelope, usage = parse_envelope(self.sender.send_body(payload, timeout=timeout))
            if (envelope.get("service_tier") != "default" or usage.input_tokens > INPUT_BUDGET
                    or usage.output_tokens > OUTPUT_LIMIT):
                raise ModelUnavailable("Live usage envelope mismatch")
            cached = usage.cached_input_tokens or 0
            charge = estimate_myr(usage.input_tokens - cached, cached, usage.output_tokens,
                                  rates=("0.125", "0.01", "0.50"),
                                  fx=Decimal("4.1692" if provenance else "4.1303")) * Decimal("1.08")
            if self.journal is not None:
                self.journal({"event": "usage_received", **trace, **asdict(usage), "estimated_myr": str(charge)})
            total, warning = budget.settle(attempt, charge)
            self._checkpoint(budget)
            if self.journal is not None:
                self.journal({"event": "settled", **trace, "cumulative_myr": str(total), "budget_warning": warning})
        except (OSError, ValueError, BudgetExceeded, ModelUnavailable):
            # Without valid usage and a durable receipt, retain the reservation and stop.
            audit("model_request", "unreconciled", evidence={
                "model_ms": round((monotonic() - started) * 1000, 2),
                **(asdict(usage) if usage is not None else {}),
            })
            if self.journal is not None:
                try:
                    self.journal({"event": "unreconciled", **trace, **(asdict(usage) if usage else {})})
                except OSError:
                    pass
            raise ModelUnavailable("Live result unavailable") from None
        evidence = {**asdict(usage), "estimated_myr": str(charge), "cumulative_myr": str(total),
                    "budget_warning": warning, "model_ms": round((monotonic() - started) * 1000, 2)}
        if report_usage is not None:
            report_usage(usage)
        try:
            result = parse_interpretation(envelope)
        except ModelUnavailable:
            audit("model_request", "fallback", evidence=evidence)
            raise
        audit("model_request", "classified", evidence={
            **evidence, "intent": result.intent.value, "attack": Signal.ATTACK in result.signals,
            "model_language": result.language.value,
        }, confidence=result.confidence)
        return result

    def _checkpoint(self, budget):
        self.save_receipt(budget.receipt)
        if self.load_receipt() != budget.receipt:
            raise BudgetExceeded("Budget receipt could not be confirmed")
