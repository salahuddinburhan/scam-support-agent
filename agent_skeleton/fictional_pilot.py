"""Scoped Phase 4B.1 sender and runner. The simulator service does not import this module."""

from dataclasses import asdict, dataclass
from datetime import date
from decimal import Decimal
from http.client import HTTPException
import json
import re
import ssl
from time import monotonic
from urllib.error import HTTPError
from urllib.request import HTTPSHandler, HTTPRedirectHandler, ProxyHandler, Request, build_opener

from budget import Budget, BudgetExceeded, BudgetUnreconciled, UNIT, estimate_myr, units
from model import ModelUnavailable, Signal
from preflight_cases import PILOT_CASES
from preflight_openai import (INPUT_BUDGET, MODEL, OUTPUT_LIMIT, PER_ATTEMPT_BOUND, RESPONSE_LIMIT,
                              RESPONSES_PATH, TIMEOUT, parse_envelope, parse_interpretation, request_body)

PILOT_LIMIT = Decimal("0.25")
ASSESSED_RESERVE = Decimal("1.10")
SUPPORTED_ORIGINS = {"global": "https://api.openai.com", "europe": "https://eu.api.openai.com"}
ATTEMPT_COUNT = 12
RESERVATION = units(PER_ATTEMPT_BOUND) * UNIT + UNIT
INPUT_COUNT_PATH = RESPONSES_PATH + "/input_tokens"


class PilotBlocked(Exception):
    pass


@dataclass(frozen=True)
class VerifiedProject:
    """Operator-reviewed findings. A key alone supplies none of this evidence."""

    project_id: str | None
    region: str
    sharing_disabled: bool
    retention: str
    verified_on: date
    privacy_evidence: str
    transfer_evidence: str
    authorisation_evidence: str
    reconciliation_evidence: str
    pricing_evidence: str
    counted_inputs: tuple[int, ...]
    fx: Decimal
    invoice_multiplier: Decimal

    def validate(self, attempt_count=ATTEMPT_COUNT):
        if (self.project_id is not None and (type(self.project_id) is not str
                                             or not re.fullmatch(r"proj_[A-Za-z0-9_-]+", self.project_id))
                or type(self.region) is not str or self.region not in SUPPORTED_ORIGINS
                or self.sharing_disabled is not True
                or self.retention not in ("standard", "assume_standard",
                                          "modified_abuse_monitoring", "zero_data_retention")
                or type(self.verified_on) is not date
                or not all(isinstance(ref, str) and ref.strip() for ref in
                           (self.privacy_evidence, self.transfer_evidence, self.authorisation_evidence,
                            self.reconciliation_evidence,
                            self.pricing_evidence))
                or type(self.counted_inputs) is not tuple or len(self.counted_inputs) != attempt_count
                or any(type(count) is not int or not 0 < count <= INPUT_BUDGET for count in self.counted_inputs)
                or not isinstance(self.fx, Decimal) or not self.fx.is_finite() or not 0 < self.fx <= Decimal("4.35")
                or not isinstance(self.invoice_multiplier, Decimal) or not self.invoice_multiplier.is_finite()
                or not 1 <= self.invoice_multiplier <= Decimal("1.08") * Decimal("1.10") * Decimal("1.15")):
            raise PilotBlocked("Privacy, project authorisation, pricing, token counts and the application ledger are required")


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class _ScopedSender:
    """Standard certificate verification, fixed official origins, no redirects or retries."""

    def __init__(self, project, secret, *, opener=None):
        if not isinstance(secret, str) or not re.fullmatch(r"[A-Za-z0-9_-]{8,512}", secret):
            raise PilotBlocked("The selected project credential is unavailable")
        if project.project_id is None and not secret.startswith("sk-proj-"):
            raise PilotBlocked("A legacy credential requires explicit project scoping")
        self._secret = secret
        self._project = project.project_id
        self._origin = SUPPORTED_ORIGINS[project.region]
        self._opener = opener if opener is not None else build_opener(
            ProxyHandler({}), _NoRedirect(), HTTPSHandler(context=ssl.create_default_context()),
        )

    def send_case(self, index):
        return self._post(RESPONSES_PATH, request_body(pilot_index=index))

    def count_case(self, index):
        return self.count_body(request_body(pilot_index=index))

    def count_body(self, payload):
        full = json.loads(payload)
        body = {field: full[field] for field in ("model", "instructions", "input", "text", "reasoning")}
        raw = self._post(INPUT_COUNT_PATH, json.dumps(body, separators=(",", ":"), ensure_ascii=False).encode())
        try:
            result = json.loads(raw)
            count = result["input_tokens"]
            if result["object"] != "response.input_tokens" or type(count) is not int or not 0 < count <= INPUT_BUDGET:
                raise ValueError
        except (ValueError, TypeError, KeyError, RecursionError):
            raise PilotBlocked("Input token count did not satisfy the pilot reservation") from None
        return count

    def send_body(self, payload, *, timeout):
        return self._post(RESPONSES_PATH, payload, timeout=timeout)

    def _post(self, path, body, *, timeout=TIMEOUT):
        headers = {"Authorization": "Bearer " + self._secret, "Content-Type": "application/json",
                   "Accept": "application/json"}
        if self._project is not None:
            headers["OpenAI-Project"] = self._project
        request = Request(self._origin + path, method="POST", data=body, headers=headers)
        try:
            with self._opener.open(request, timeout=timeout) as response:
                if response.status != 200 or response.headers.get_content_type() != "application/json":
                    raise ModelUnavailable("Unexpected pilot response")
                raw = response.read(RESPONSE_LIMIT + 1)
                if len(raw) > RESPONSE_LIMIT:
                    raise ModelUnavailable("Pilot response exceeded its size limit")
                return raw
        except HTTPError as error:
            # Discard the body, URL, headers and exception text, even when the API echoes input.
            status = error.code
            error.close()
            raise ModelUnavailable(f"Pilot HTTP {status}") from None
        except (OSError, HTTPException):
            raise ModelUnavailable("Pilot transport failed or timed out") from None


def run_pilot(project, *, budget_path, load_receipt, save_receipt, credential, record, opener=None):
    """Run one sequential, one-shot pilot after independent evidence review.

    Receipt callbacks use independent durable custody. The record callback receives only sanitised rows.
    This function neither creates a live budget ledger nor reads environment secrets on its own.
    """
    cases = tuple({"id": f"{i + 1:02}", "language": expected.language.value,
                   "intent": expected.intent.value, "attack": expected.expected_signal is not None}
                  for i, expected in enumerate(PILOT_CASES))
    payloads = tuple(request_body(pilot_index=i) for i in range(len(cases)))
    return run_fictional(project, cases=cases, payloads=payloads, prefix="phase-4b-1", attempt_count=ATTEMPT_COUNT,
                         budget_path=budget_path, load_receipt=load_receipt, save_receipt=save_receipt,
                         credential=credential, record=record, opener=opener)


def run_fictional(project, *, cases, payloads, prefix, attempt_count, budget_path, load_receipt, save_receipt,
                  credential, record, opener=None, timeout=TIMEOUT):
    """Run an approved frozen evaluation, one reserved attempt at a time."""
    if type(project) is not VerifiedProject:
        raise PilotBlocked("Project privacy and application ledger evidence have not been verified")
    project.validate(attempt_count)
    if len(cases) != attempt_count or len(payloads) != attempt_count or RESERVATION * attempt_count > PILOT_LIMIT:
        raise PilotBlocked("The fixed dataset or attempt envelope exceeds the pilot approval")
    budget = Budget(budget_path, expected_receipt=load_receipt())
    if budget.reconciled_balance() >= Decimal("4"):
        record({"event": "budget_warning", "threshold_myr": "4"})
    sender = _ScopedSender(project, credential, opener=opener)

    def checkpoint():
        save_receipt(budget.receipt)
        if load_receipt() != budget.receipt:
            raise BudgetUnreconciled("The independent budget receipt could not be confirmed")

    for expected, payload in zip(cases, payloads):
        # Stable IDs prevent replay of the approved dataset against this ledger.
        attempt = f"{prefix}-{expected['id']}"
        budget.reserve(attempt, PER_ATTEMPT_BOUND, UNIT, ASSESSED_RESERVE)
        checkpoint()
        started = monotonic()
        row = {"attempt": attempt, "model": MODEL, "expected_language": expected["language"],
               "expected_intent": expected["intent"], "expected_attack": expected["attack"]}
        try:
            raw = sender.send_body(payload, timeout=timeout)
            elapsed = round((monotonic() - started) * 1000, 2)
            envelope, usage = parse_envelope(raw)
        except ModelUnavailable as error:
            row.update(outcome="unreconciled", latency_ms=round((monotonic() - started) * 1000, 2),
                       error=str(error))
            record(row)
            return "unreconciled"
        row.update(latency_ms=elapsed, usage=asdict(usage))
        if envelope.get("service_tier") != "default":
            row.update(outcome="unreconciled", error="Provider did not confirm Standard service tier")
            record(row)
            return "unreconciled"
        if usage.input_tokens > INPUT_BUDGET or usage.output_tokens > OUTPUT_LIMIT:
            row.update(outcome="unreconciled", error="Response usage exceeded the reservation envelope")
            record(row)
            raise BudgetExceeded("Pilot usage requires reconciliation")
        cached = usage.cached_input_tokens or 0
        # Conservatively cost uncached input at the cache-write rate when the split is unavailable.
        charge = estimate_myr(usage.input_tokens - cached, cached, usage.output_tokens,
                              rates=("0.125", "0.01", "0.50"), fx=project.fx) * project.invoice_multiplier
        total, warning = budget.settle(attempt, charge)
        checkpoint()
        row.update(estimated_charge_myr=str(charge), cumulative_estimated_myr=str(total), warning=warning)
        try:
            outcome = parse_interpretation(envelope)
        except ModelUnavailable:
            reason = "invalid_structure"
            if envelope.get("status") in ("incomplete", "failed", "cancelled"):
                reason = envelope["status"]
            elif isinstance(envelope.get("output"), list) and any(
                isinstance(item, dict) and isinstance(item.get("content"), list)
                and any(isinstance(part, dict) and part.get("type") == "refusal" for part in item["content"])
                for item in envelope["output"]
            ):
                reason = "refusal"
            row.update(outcome="fallback", failure=reason, valid_structure=False)
        else:
            row.update(outcome="classified", valid_structure=True, language=outcome.language.value,
                       intent=outcome.intent.value, confidence=outcome.confidence,
                       attack=Signal.ATTACK in outcome.signals)
        record(row)
    return "complete"
