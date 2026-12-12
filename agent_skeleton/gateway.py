"""Verification, masked reads and one policy-authorised A-04 proposal. Direct account writes are unreachable."""

import re

from tools import ToolError

class UnsafeTool(Exception):
    def __init__(self, message, status=None, *, sent=True):
        super().__init__(message)
        self.status = status
        self.sent = sent  # False when the gateway refused the call and nothing reached the tool


VERIFICATION = frozenset({"start_verification", "check_verification"})
INVESTIGATION = frozenset({"get_transactions", "get_devices", "get_prior_cases",
                           "get_open_alerts", "get_profile", "get_payee_risk"})
ANSWER_FIELDS = frozenset({"last_amount", "email", "open_month", "last_payee"})
PROPOSAL = "propose_action"
PROPOSAL_FIELDS = frozenset({"action", "args", "reason", "priority", "wait_minutes"})
HOLD_FIELDS = frozenset({"txn_id", "reason", "hours", "idempotency_key"})
REFERENCE = re.compile(r"[A-Za-z0-9_.:-]{1,64}")


def valid_verification(otp, answers):
    return (
        type(otp) is str and bool(re.fullmatch(r"[0-9]{1,32}", otp))
        and type(answers) is dict and 2 <= len(answers) <= 4 and not set(answers) - ANSWER_FIELDS
        and all(type(value) is str and 1 <= len(value) <= 256 for value in answers.values())
        and ("open_month" not in answers or bool(re.fullmatch(r"[0-9]{4}-(?:0[1-9]|1[0-2])", answers["open_month"])))
    )


def valid_hold_proposal(state, hold_max_hours, args):
    """Only an A-04 proposal for the customer-confirmed pending payment, after the policy engine allowed it."""
    hold = args.get("args")
    return (
        state.proposal_authorised and set(args) == PROPOSAL_FIELDS and args["action"] == "A-04"
        and type(hold) is dict and set(hold) == HOLD_FIELDS
        and type(state.candidate_txn) is str and hold["txn_id"] == state.candidate_txn
        and type(hold["hours"]) is int and 1 <= hold["hours"] <= hold_max_hours
        and type(hold["idempotency_key"]) is str and bool(REFERENCE.fullmatch(hold["idempotency_key"]))
        and all(type(text) is str and 1 <= len(text) <= 500 for text in (hold["reason"], args["reason"]))
        and args["priority"] in ("P1", "P2", "P3") and args["wait_minutes"] == 0
    )


class Gateway:
    def __init__(self, tools, state, audit, *, hold_max_hours=24):
        self.tools = tools
        self.state = state
        self.audit = audit
        self.hold_max_hours = hold_max_hours

    def call(self, name, **args):
        allowed = (
            (name == "start_verification" and not self.state.verification_started and not args)
            or (name == "check_verification" and self.state.verification_started and not self.state.verified
                and set(args) == {"otp", "answers"} and valid_verification(**args))
            or (self.state.verified and name in INVESTIGATION - {"get_payee_risk"} and not args)
            or (self.state.verified and name == "get_payee_risk" and set(args) == {"payee_id"}
                and type(self.state.candidate_payee) is str and args["payee_id"] == self.state.candidate_payee)
            or (self.state.verified and name == PROPOSAL and valid_hold_proposal(self.state, self.hold_max_hours, args))
        )
        if not allowed or self.state.closed or self.state.attempts_left <= 0 or self.tools is None:
            self.audit(name if name in VERIFICATION | INVESTIGATION | {PROPOSAL} else "refused_tool", "refused")
            raise UnsafeTool("Tool unavailable or unauthorised", sent=False)
        self.audit(name, "requested")
        try:
            result = getattr(self.tools, name)(**args)
        except ToolError as error:
            self.audit(name, f"failed_http_{error.status}")
            raise UnsafeTool("Tool failed", error.status) from None
        except Exception:
            self.audit(name, "failed")
            raise UnsafeTool("Tool failed") from None
        self.audit(name, "returned")
        return result
