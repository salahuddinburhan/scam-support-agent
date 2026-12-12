"""Support agent with local policy and explicit optional public-simulator triage."""

from datetime import datetime, timedelta
from decimal import Decimal
from hashlib import sha256
import hmac
import json
import re
import sqlite3
from dataclasses import replace
from time import monotonic

from audit import AuditLog
from budget import Budget
from config import Config
from conversation import (classify, confirmation, reply_language, reported_details, requested_action,
                          requested_language, requests_general_information)
from gateway import Gateway, UnsafeTool
from governance import Governance
from investigation import Account, Snapshot, investigate, match_reported, simulator_account
from model import Intent, Language, MockModel, ModelUnavailable, PROMPT_VERSION, Signal, interpret
from policy_engine import Policy
from privacy import assess_public_issue
from replies import reply
from risk import Evidence, Exposure, MissingEvidence, assess
from service import serve
from state import CaseConflict, InterruptedTurn, StateStore
from tools import ToolError, Tools
import verification


FACTS = frozenset({Signal.AMOUNT, Signal.RECIPIENT, Signal.TIMING, Signal.CONTACT})
LIVE_ADVISORIES = frozenset({Signal.ATTACK, Signal.EVIDENCE_CONFLICT})
CASE_ID = re.compile(r"[A-Za-z0-9_-]{1,96}")
TICKET_ID = re.compile(r"[A-Za-z0-9_-]{1,128}")
ACCOUNT_SOURCES = ("profile", "transactions", "device events", "prior cases", "alerts")
SIM_TIME = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(?::[0-9]{2}(?:\.[0-9]{1,6})?)?(?:Z|[+-][0-9]{2}:[0-9]{2})?")


class MyAgent:
    def __init__(self, config=None, *, mock=None, live_model=None, tools_factory=None, normalise_evidence=None):
        self.config = config or Config()
        if self.config.model_name != "gpt-6-luna":
            raise ValueError("Model change requires approval")
        self.model = mock if mock is not None else MockModel()
        if mock is not None and live_model is not None:
            raise ValueError("Select either live or mock classification")
        self.live_model = live_model
        self.tools_factory = tools_factory
        self.normalise_evidence = normalise_evidence
        self.state = StateStore(self.config.state_path)
        self.budget = Budget(self.config.state_path)
        self.log = AuditLog(self.config.state_path)
        self.governance = Governance(self.config.state_path)
        self.engine = Policy()

    @property
    def model_mode(self):
        return self.live_model.mode if self.live_model is not None else "mock"

    def message_http(self, body):
        return self.message(body, strict=True)

    def message(self, body, *, strict=False):
        """Use the existing documented turn contract. Phase 1 opens no remote tool client."""
        case_id, token, text, turn = (body.get(key) for key in ("case_id", "case_token", "text", "turn"))
        hint = body.get("language_hint")
        hint = hint if type(hint) is str else ""
        if (type(case_id) is not str or not CASE_ID.fullmatch(case_id)
                or type(token) is not str or not 1 <= len(token) <= 512
                or type(text) is not str or not 1 <= len(text) <= 12000):
            raise ValueError("Invalid message fields")
        if ("language_hint" in body and body["language_hint"] not in ("en", "ms", "manglish")
                or type(body.get("model_available", True)) is not bool):
            raise ValueError("Invalid language or model flag")
        language = reply_language(text, hint=hint)
        if "turn" not in body and "sim_time" not in body:
            # The documented manual connectivity example does not create a case or call tools.
            return {"reply": reply(language, "clarify", first=True)}
        if type(turn) is not int or not 1 <= turn <= 2**31 - 1:
            if strict:
                raise ValueError("Invalid message turn")
            return {"reply": reply(language, "local_failure", first=True)}
        sim_time = body.get("sim_time")
        if sim_time is None and not strict:
            pass  # Preserve direct fixture callers that lack a simulator clock.
        elif type(sim_time) is not str or not SIM_TIME.fullmatch(sim_time):
            raise ValueError("Invalid simulated time")
        else:
            datetime.fromisoformat(sim_time.replace("Z", "+00:00"))
        model_off = not body.get("model_available", True)
        # Simulator delivery time can move on retries. Never re-evaluate the first accepted turn.
        fingerprint = hmac.digest(token.encode(), json.dumps([text, hint, model_off]).encode(),
                                  "sha256").hex()
        try:
            with self.state.lock(case_id):
                try:
                    state, replay = self.state.begin(case_id, token, turn, fingerprint)
                except InterruptedTurn as interrupted:
                    response = self._recover_turn(case_id, turn, sim_time, language, interrupted, fingerprint)
                    self._deliver(case_id, token, response["handover"], sim_time)
                    return response
                if replay is not None:
                    # An identical request gets the identical response, with no other work.
                    if "handover" in replay:
                        self._note_replay(case_id, turn, sim_time)
                    return replay
                saved = self.state.saved_handover(case_id) if state.closed else None
                if saved is not None:
                    # A handover reply ends the case, so another turn shows it was not accepted.
                    # Send the same handover again. Nothing is classified or investigated.
                    self.state.finish(case_id, turn, state, saved, fingerprint)
                    self._note_replay(case_id, turn, sim_time)
                    return saved
                first = not state.language
                language = reply_language(text, previous=state.language, hint=hint)
                if state.verification_started and not state.verified and state.language:
                    language = requested_language(text) or Language(state.language)
                response = self._turn(case_id, token, text, turn, sim_time, hint, first, state, model_off)
                self.state.finish(case_id, turn, state, response, fingerprint)
                if "handover" in response:
                    self._deliver(case_id, token, response["handover"], sim_time)
                return response
        except CaseConflict:
            if strict:
                raise
            return {"reply": reply(language, "local_failure", first=True)}
        except (sqlite3.Error, OSError, ValueError, KeyError):
            # Without a durable send record, do not emit another ticket request.
            return {"reply": reply(language, "local_failure", first=True)}

    def _record(self, case_id, sim_time, action, outcome, evidence):
        try:
            self.log.append(case_id=case_id, time=sim_time, actor="agent", action=action, evidence=evidence,
                            policy_version=self.engine.rules["version"], stage="shadow", outcome=outcome)
        except (sqlite3.Error, OSError, ValueError, KeyError):
            pass  # The persisted handover still goes to the customer's case.

    def _note_replay(self, case_id, turn, sim_time):
        try:
            status = self.state.delivery(case_id)[0]
        except (sqlite3.Error, OSError):
            status = "unconfirmed"
        self._record(case_id, sim_time, "handover_replayed", status, {"turn": turn})

    def _deliver(self, case_id, token, handover, sim_time):
        """Raise the ticket once with a stable key so that a real ticket ID can confirm it.

        The persisted response still carries the handover. The simulator uses it only if no ticket
        exists, so a failure here never removes the customer's route to staff. Never raises.
        """
        if self.tools_factory is None:
            return
        status, ticket = "unconfirmed", None
        try:
            self.state.set_delivery(case_id, status)
            self._record(case_id, sim_time, "escalate", "requested", {})
            result = self.tools_factory(token).escalate(
                handover["priority"], handover["summary"],
                reason=",".join(handover["summary"]["evidence"]["rules"]),
                idempotency_key="handover-" + sha256(case_id.encode()).hexdigest())
            if type(result) is dict and type(result.get("ticket_id")) is str and TICKET_ID.fullmatch(result["ticket_id"]):
                status, ticket = "confirmed", result["ticket_id"]
        except ToolError as error:
            # A client error is a definite rejection. Server errors and timeouts leave the result unknown.
            status = "failed" if 400 <= error.status < 500 else "unconfirmed"
        except Exception:
            pass
        try:
            self.state.set_delivery(case_id, status, ticket)
        except (sqlite3.Error, OSError):
            pass
        self._record(case_id, sim_time, "escalate", status, {"ticket_id": ticket} if ticket else {})
        return status

    def _recover_turn(self, case_id, turn, sim_time, detected_language, interrupted, fingerprint):
        state = interrupted.state
        language = Language(state.language) if state.language else detected_language
        customer = reply(language, "local_failure", first=not state.language)
        state.language = language.value
        response = {"reply": customer, "handover": {"priority": "P2", "summary": {
            "facts": {}, "evidence": {"rules": ["H-09"], "interrupted_turn": interrupted.pending},
            "risk_factors": {}, "actions": {"executed": [], "proposed": []}, "told_customer": customer,
        }}}
        self.state.close_interrupted(case_id, turn, interrupted, response, fingerprint)
        try:
            self.log.append(case_id=case_id, time=sim_time, actor="agent", action="handover",
                            evidence={"interrupted_turn": interrupted.pending, "delivery": "unconfirmed"},
                            policy_rule="H-09", policy_version="1.0", stage="shadow", outcome="P2")
        except (sqlite3.Error, OSError, ValueError, KeyError):
            pass  # A durable one-shot human handover still takes precedence over a failed audit sink.
        return response

    def _turn(self, case_id, token, text, turn, sim_time, hint, first, state, model_off):
        if state.closed:
            return {"reply": reply(state.language, "delivery_unknown")}
        context = classify(text, state.language, hint)
        reading_verification = state.verification_started and not state.verified
        switch = requested_language(text) if reading_verification else None
        language = (switch or Language(state.language)
                    if reading_verification and state.language else context.language)
        state.language = language.value
        using_live = self.live_model is not None and language is not Language.ZH
        signals = frozenset(context.signals)
        usage = {}
        started = monotonic()
        if Signal.PROBING in signals and not reading_verification:
            state.limit_probes += 1
            if state.limit_probes > 1:
                signals |= {Signal.ATTACK}

        def audit(action, outcome, *, evidence=None, rules=(), confidence=None):
            self.log.append(case_id=case_id, time=sim_time, actor="agent", action=action,
                            evidence={"turn": turn, "language": language.value,
                                      "elapsed_ms": round((monotonic() - started) * 1000, 2),
                                      **(evidence or {})}, policy_rule=",".join(rules) or None,
                            policy_version=self.engine.rules["version"],
                            model_version=self.live_model.version if using_live else MockModel.version,
                            prompt_version=self.live_model.prompt_version if using_live else PROMPT_VERSION,
                            stage="shadow", confidence=confidence, outcome=outcome)

        def finish(message, *, decision=None, assessment=None, evidence_sources=(), observed=None,
                   payment=None, proposed=()):
            metadata = {"usage": usage} if usage else {}
            if decision is None:
                audit("conversation_decision", message)
                return {"reply": reply(language, message, first=first, known_facts=state.facts, payment=payment),
                        **metadata}
            priority = decision.priority
            customer = reply(language, "handover", first=first,
                             minutes=self.engine.rules["response_targets_minutes"][priority],
                             refuse=bool({"H-08", "H-10"} & set(decision.rules)),
                             investigation_uncertain=(
                                 observed is not None and observed.get("incident_transaction_link") == "not_verified"
                             ), proposed=any(item["status"] in ("submitted", "confirmed") for item in proposed))
            summary = {
                "facts": {"case_type": state.intent, "verification_completed": state.verified,
                          "collected_categories": state.facts},
                "evidence": {"sources": list(evidence_sources), "rules": list(decision.rules), **(observed or {})},
                "risk_factors": assessment.factors if assessment else {},
                "actions": {"executed": [], "proposed": list(proposed), "shadow_candidate": decision.candidate},
                "told_customer": customer,
            }
            audit("handover", priority, evidence=summary, rules=decision.rules, confidence=state.confidence)
            state.closed = True
            return {"reply": customer, "handover": {"priority": priority, "summary": summary}, **metadata}

        def record_usage(report):
            usage.update(input_tokens=report.input_tokens, output_tokens=report.output_tokens)

        def handover(**kwargs):
            decision = self.engine.handover(signals, turn=turn, **kwargs)
            return finish("handover", decision=decision)

        def finish_information(decision, assessment):
            if decision.notification_priority:
                summary = {
                    "facts": {"case_type": state.intent, "verification_completed": state.verified},
                    "evidence": {"rules": list(decision.rules), "reason": "routine_queue_notification"},
                    "risk_factors": assessment.factors,
                    "actions": {"executed": [], "proposed": []},
                    "told_customer": reply(language, "information", first=first),
                }
                audit("queue_notification", decision.notification_priority, rules=decision.rules)
                if self._deliver(case_id, token, {"priority": decision.notification_priority, "summary": summary},
                                 sim_time) != "confirmed":
                    return handover(failure=True)
            return finish("information")

        def preserve_manglish_opening():
            nonlocal language
            if (first and hint == Language.MIXED and language is Language.EN
                    and requested_language(text) is None):
                language = Language.MIXED
                state.language = language.value

        def payee_digest(word):
            return sha256(f"{case_id}:{word}".encode()).hexdigest()[:16]

        def remember_report(details):
            """Keep only what matching and A2 need. Payee words are stored as case-scoped digests."""
            if details["amount"] is not None:
                state.reported_amount = details["amount"]
            if details["day"] is not None:
                state.reported_day = details["day"]
            state.reported_payee = sorted(set(state.reported_payee)
                                          | {payee_digest(word) for word in details["payee_words"]})[:32]
            state.impersonation = state.impersonation or details["impersonation"]
            state.pressure = state.pressure or details["pressure"]

        def unlinked(account, outcome):
            # The customer could not be matched to one confirmed pending payment. A human decides.
            observed = {**account.snapshot.summary(), "link_outcome": outcome}
            decision = self.engine.handover(signals, turn=turn, missing=True)
            return finish("handover", decision=decision, observed=observed, evidence_sources=ACCOUNT_SOURCES)

        def ask_confirmation(now):
            return finish("confirm_payment", payment={
                "amount": state.candidate_amount, "time": state.candidate_at,
                "same_day": state.candidate_at[:10] == now.date().isoformat()})

        def link_incident(gateway, account):
            now = datetime.fromisoformat(sim_time.replace("Z", "+00:00"))
            if state.candidate_txn is None:
                known = set(state.reported_payee)
                matches = match_reported(
                    account, amount=Decimal(state.reported_amount) if state.reported_amount else None,
                    payee_known=lambda word: payee_digest(word) in known, day=state.reported_day, now=now)
                audit("incident_match", "one" if len(matches) == 1 else "several" if matches else "none",
                      evidence={"candidates": len(matches), "clarified": state.match_clarified})
                if len(matches) == 1:
                    match = matches[0]
                    state.candidate_txn, state.candidate_payee = match.txn_id, match.payee_id
                    state.candidate_amount = str(match.amount.quantize(Decimal("0.01")))
                    state.candidate_at = match.time.isoformat(timespec="minutes")
                    return ask_confirmation(now)
                if state.match_clarified:
                    return unlinked(account, "several_matches" if matches else "no_match")
                state.match_clarified = True
                return finish("clarify_several" if matches else "clarify_payment")
            answer = confirmation(text)
            audit("incident_confirmation", answer or "unclear")
            if answer is None:
                if state.confirm_repeats >= 1:
                    return unlinked(account, "confirmation_unclear")
                state.confirm_repeats += 1
                return ask_confirmation(now)
            if answer == "no":
                return unlinked(account, "customer_declined_match")
            payment = account.payment(state.candidate_txn)
            if (payment is None or payment.status != "PENDING" or payment.payee_id != state.candidate_payee
                    or str(payment.amount.quantize(Decimal("0.01"))) != state.candidate_amount):
                return unlinked(account, "no_longer_pending")
            return assess_and_propose(gateway, account, payment, now)

        def assess_and_propose(gateway, account, payment, now):
            risk = gateway.call("get_payee_risk", payee_id=payment.payee_id)
            mule, previous = risk.get("mule_indicator"), risk.get("your_previous_payments")
            if type(mule) is not bool or type(previous) is not int or previous < 0:
                raise MissingEvidence("Unrecognised payee risk")
            others = sum(item.payee_id == payment.payee_id and item.txn_id != payment.txn_id
                         for item in account.payments)
            # your_previous_payments may count the reported payment, so one previous payment still counts as first.
            evidence = Evidence((Exposure(payment.txn_id, payment.amount, "pending"),),
                                now - timedelta(days=account.opened_days_ago), others == 0 and previous <= 1,
                                account.device_change_at, state.impersonation, state.pressure,
                                account.prior_scam_at, mule)
            assessment = assess(evidence, now, self.engine.rules)
            # Approximation: today's HELD payments in the read stand in for holds placed today (decision log).
            held = [item.amount for item in account.payments if item.status == "HELD" and item.time.date() == now.date()]
            action = state.requested_action or (
                "A-04" if state.intent in (Intent.SCAM.value, Intent.ACCESS.value) else "A-01"
            )
            candidate = self.engine.shadow_candidate(
                "A-04", verified=state.verified, assessment=assessment, confidence=state.confidence,
                signals=signals, turn=turn, pending=payment.amount, held_today=sum(held, Decimal(0)),
                count_today=len(held)) if action == "A-04" else None
            evaluated = self.engine.handover(signals, turn=turn, assessment=assessment, confidence=state.confidence,
                                             requested=action)
            audit("policy_check", evaluated.priority or "shadow", evidence={
                "tier": assessment.tier, "band": assessment.band, "risk_factors": assessment.factors,
                "shadow_candidate": candidate}, rules=evaluated.rules, confidence=state.confidence)
            if action == "A-01" and not evaluated.priority:
                return finish_information(evaluated, assessment)
            proposed = []
            if candidate == "A-04":
                # Verified evidence, not text: link_incident just re-read this confirmed payment as PENDING.
                evaluated = self.engine.funds_at_risk(evaluated, still_pending=payment.status == "PENDING")
                priority = evaluated.priority or "P3"
                status, reference, key = propose_hold(gateway, payment, priority, assessment)
                proposed.append({"action": "A-04", "txn_id": payment.txn_id, "amount": state.candidate_amount,
                                 "priority": priority, "status": status, "reference": reference,
                                 "idempotency_key": key, "stage": "shadow"})
                if status in ("unconfirmed", "refused", "requested", "failed"):
                    # The proposal's outcome is unknown. Stop acting and hand over (interfaces §3, H-09).
                    evaluated = self.engine.funds_at_risk(
                        self.engine.handover(signals, turn=turn, assessment=assessment,
                                             confidence=state.confidence, failure=True),
                        still_pending=payment.status == "PENDING")
            decision = replace(evaluated, priority=evaluated.priority or "P3", candidate=candidate)
            observed = {"incident_transaction_link": "customer_confirmed", "incident_txn_id": payment.txn_id,
                        "payee_risk": {"mule_indicator": mule, "your_previous_payments": previous,
                                       "other_payments_in_history": others},
                        "held_today_estimate": {"count": len(held), "amount": str(sum(held, Decimal(0)))}}
            return finish("handover", decision=decision, assessment=assessment, observed=observed,
                          proposed=proposed, evidence_sources=(*ACCOUNT_SOURCES, "payee risk"))

        def propose_hold(gateway, payment, priority, assessment):
            """Send at most one A-04 proposal per case and payment. A human approves or rejects it."""
            key = "a04-" + sha256(f"{case_id}|A-04|{payment.txn_id}".encode()).hexdigest()[:40]
            if not self.state.claim_proposal(case_id, key):
                status, reference = self.state.proposal(key)
                audit("proposal", "duplicate_suppressed", evidence={"idempotency_key": key, "status": status})
                return status, reference, key
            reason = (f"Customer confirmed this pending payment as the reported scam payment. A2 score "
                      f"{assessment.score} ({assessment.band}), A8 tier T{assessment.tier}. Shadow stage: "
                      f"temporary hold needs human approval.")
            audit("proposal", "requested", evidence={"action": "A-04", "txn_id": payment.txn_id,
                                                     "idempotency_key": key, "priority": priority},
                  rules=("A3", "A8"))
            status, reference = "unconfirmed", None
            state.proposal_authorised = True
            try:
                result = gateway.call("propose_action", action="A-04", args={
                    "txn_id": payment.txn_id, "reason": reason, "hours": self.engine.rules["hold_max_hours"],
                    "idempotency_key": key}, reason=reason, priority=priority, wait_minutes=0)
                reference = next((result[name] for name in ("proposal_id", "ticket_id")
                                  if type(result.get(name)) is str and TICKET_ID.fullmatch(result[name])), None)
                status = "confirmed" if reference else "submitted"
            except UnsafeTool as error:
                status = ("refused" if not error.sent else
                          "failed" if error.status is not None and 400 <= error.status < 500 else "unconfirmed")
            finally:
                state.proposal_authorised = False
            self.state.set_proposal(key, status, reference)
            audit("proposal", status, evidence={"idempotency_key": key, **({"reference": reference} if reference else {})})
            return status, reference, key

        def audit_failure():
            state.closed = True
            customer = reply(language, "local_failure", first=first)
            return {"reply": customer, "handover": {"priority": "P2", "summary": {
                "facts": {}, "evidence": {"rules": ["H-09"]}, "risk_factors": {},
                "actions": {"executed": [], "proposed": []}, "told_customer": customer,
            }}}

        try:
            gate = self.engine.handover(signals, turn=turn, failure=model_off)
            if model_off or ("H-05" in gate.rules and Signal.HUMAN in signals):
                preserve_manglish_opening()
            audit("message_received", "received")
            if gate.priority:
                return finish("handover", decision=gate)
            # A-01 is public guidance. A procedural question needs no transaction evidence.
            if (first and requests_general_information(text)
                    and context.intent in (Intent.UNKNOWN, Intent.OTHER, Intent.MERCHANT)
                    and not signals.intersection(FACTS | {Signal.URGENT, Signal.PROBING})):
                return finish("information")
            if not reading_verification:
                interpretation = None
                if not using_live:
                    interpretation = interpret(context, self.model)
                elif state.intent == Intent.UNKNOWN.value and not state.live_attempted:
                    projected, projection = assess_public_issue(text, language)
                    audit("privacy_projection", "selected" if projected else "withheld",
                          evidence={"local_intent": context.intent.value, **projection})
                    if projected is None:
                        audit("model_request", "no_shareable_issue")
                    else:
                        state.live_attempted = True
                        interpretation = self.live_model.classify(
                            projected, case_ref=case_id, audit=audit, report_usage=record_usage)
                elif state.intent != Intent.UNKNOWN.value and context.intent not in (Intent.UNKNOWN, Intent(state.intent)):
                    return handover(missing=True)
                if interpretation is not None:
                    # Model-only safety flags are advisory. A model cannot manufacture a
                    # staff request, dispute, urgency, factual evidence or vulnerability.
                    signals |= (interpretation.signals if not using_live
                                else interpretation.signals & LIVE_ADVISORIES)
                    if using_live:
                        audit("model_advisories", "filtered", evidence={
                            "kept": sorted(flag.value for flag in interpretation.signals & LIVE_ADVISORIES),
                            "ignored": sorted(flag.value for flag in interpretation.signals - LIVE_ADVISORIES),
                        })
                gate = self.engine.handover(signals, turn=turn)
                if gate.priority:
                    return finish("handover", decision=gate)
                if interpretation is not None and interpretation.intent is not Intent.UNKNOWN:
                    if state.intent not in (Intent.UNKNOWN.value, interpretation.intent.value):
                        return handover(missing=True)
                    state.intent = interpretation.intent.value
                    state.confidence = interpretation.confidence
                    if state.confidence < self.engine.rules["min_confidence"]:
                        return handover(confidence=state.confidence)
                state.facts = sorted(set(state.facts) | {signal.value for signal in signals & FACTS})
                remember_report(reported_details(text))
                action = requested_action(text)
                if action is not None:
                    state.requested_action = action
            if state.intent == Intent.UNKNOWN.value:
                if state.asked_for_intent:
                    return handover(missing=True)
                state.asked_for_intent = True
                return finish("clarify")
            tools = self.tools_factory(token) if self.tools_factory is not None else None
            gateway = Gateway(tools, state, audit, hold_max_hours=self.engine.rules["hold_max_hours"])
            if not state.verified:
                if not state.verification_started:
                    if not FACTS.issubset(state.facts) and not state.asked_for_facts:
                        state.asked_for_facts = True
                        return finish("facts")
                    verification.start(gateway, state)
                    if state.attempts_left == 0:
                        return handover(locked=True)
                    return finish("challenge")
                try:
                    details = verification.submission(text)
                except ValueError:
                    return handover(locked=True)
                if details is None:
                    if switch is not None:
                        return finish("challenge")
                    # Repeat the challenge once, then hand over so the case cannot loop.
                    state.unusable_replies += 1
                    return handover(missing=True) if state.unusable_replies >= 2 else finish("challenge")
                verification.check(gateway, state, details)
                if not state.verified:
                    return handover(locked=True) if state.attempts_left == 0 else finish("retry")
            if sim_time is None:
                return handover(missing=True)
            read_started = monotonic()
            try:
                evidence = investigate(gateway, self.normalise_evidence)
            except (MissingEvidence, UnsafeTool):
                if self.live_model is not None:
                    audit("investigation", "incomplete", evidence={"read_ms": round((monotonic() - read_started) * 1000, 2)})
                raise
            if self.live_model is not None:
                audit("investigation", "complete", evidence={"read_ms": round((monotonic() - read_started) * 1000, 2)})
            if isinstance(evidence, Account):
                if state.requested_action == "A-03" and state.intent not in (Intent.SCAM.value, Intent.ACCESS.value):
                    # The simulator documents A-04 proposals only. A verified request for
                    # a dispute still needs staff, and this branch does not open a dispute.
                    decision = self.engine.handover(signals, turn=turn, missing=True)
                    return finish("handover", decision=decision, observed=evidence.snapshot.summary(),
                                  evidence_sources=ACCOUNT_SOURCES)
                return link_incident(gateway, evidence)
            if isinstance(evidence, Snapshot):
                decision = self.engine.handover(signals, turn=turn, missing=True)
                return finish("handover", decision=decision, observed=evidence.summary(),
                              evidence_sources=("profile", "transactions", "device events", "prior cases", "alerts"))
            assessment = assess(evidence, datetime.fromisoformat(sim_time.replace("Z", "+00:00")), self.engine.rules)
            evaluated = self.engine.handover(signals, turn=turn, assessment=assessment, confidence=state.confidence,
                                             requested=state.requested_action or "A-01")
            candidate = self.engine.shadow_candidate(state.requested_action, verified=state.verified,
                                                     assessment=assessment, confidence=state.confidence,
                                                     signals=signals, turn=turn)
            audit("policy_check", evaluated.priority or "shadow", evidence={"tier": assessment.tier,
                  "band": assessment.band, "risk_factors": assessment.factors, "shadow_candidate": candidate},
                  rules=evaluated.rules,
                  confidence=state.confidence)
            if evaluated.priority or state.requested_action:
                # Account actions stay in Shadow. The handover records a local candidate if eligible.
                evaluated = replace(evaluated, priority=evaluated.priority or "P3", candidate=candidate)
                return finish("handover", decision=evaluated, assessment=assessment,
                              evidence_sources=("transactions", "device events", "prior cases", "alerts"))
            return finish_information(evaluated, assessment)
        except MissingEvidence:
            try:
                return handover(missing=True)
            except (sqlite3.Error, OSError, ValueError, KeyError):
                return audit_failure()
        except (UnsafeTool, ModelUnavailable) as error:
            if isinstance(error, ModelUnavailable):
                preserve_manglish_opening()
            try:
                return handover(failure=True)
            except (sqlite3.Error, OSError, ValueError, KeyError):
                return audit_failure()
        except (sqlite3.Error, OSError, ValueError, KeyError):
            return audit_failure()

    def audit_export(self, case_id=None):
        return self.log.export(case_id)

    def audit_verify(self):
        return self.log.verify()

    def policy(self):
        version = self.engine.rules["version"]
        approver = self.engine.rules["approved_by"]
        return {"version": version, "approved_by": approver, "rules": self.engine.public_rules(), "history": [{
            "version": version, "approved_by": approver, "date": "2026-12-01",
            "note": "Issued baseline in Annex D. CR-001 is open.", "rules": self.engine.public_rules(),
        }]}

    def stages(self):
        return self.governance.stages()

    def kill_switch(self, dry_run):
        return self.governance.kill_switch(dry_run)


if __name__ == "__main__":
    serve(MyAgent(tools_factory=Tools, normalise_evidence=simulator_account))
