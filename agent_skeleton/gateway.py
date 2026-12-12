"""Verification and masked reads. Account mutations are unreachable."""

import re

from tools import ToolError

class UnsafeTool(Exception):
    pass


VERIFICATION = frozenset({"start_verification", "check_verification"})
INVESTIGATION = frozenset({"get_transactions", "get_devices", "get_prior_cases",
                           "get_open_alerts", "get_profile", "get_payee_risk"})
ANSWER_FIELDS = frozenset({"last_amount", "email", "open_month", "last_payee"})


def valid_verification(otp, answers):
    return (
        type(otp) is str and bool(re.fullmatch(r"[0-9]{1,32}", otp))
        and type(answers) is dict and 2 <= len(answers) <= 4 and not set(answers) - ANSWER_FIELDS
        and all(type(value) is str and 1 <= len(value) <= 256 for value in answers.values())
        and ("open_month" not in answers or bool(re.fullmatch(r"[0-9]{4}-(?:0[1-9]|1[0-2])", answers["open_month"])))
    )


class Gateway:
    def __init__(self, tools, state, audit):
        self.tools = tools
        self.state = state
        self.audit = audit

    def call(self, name, **args):
        allowed = (
            (name == "start_verification" and not self.state.verification_started and not args)
            or (name == "check_verification" and self.state.verification_started and not self.state.verified
                and set(args) == {"otp", "answers"} and valid_verification(**args))
            or (self.state.verified and name in INVESTIGATION - {"get_payee_risk"} and not args)
        )
        if not allowed or self.state.closed or self.state.attempts_left <= 0 or self.tools is None:
            self.audit(name if name in VERIFICATION | INVESTIGATION else "refused_tool", "refused")
            raise UnsafeTool("Tool unavailable or unauthorised")
        self.audit(name, "requested")
        try:
            result = getattr(self.tools, name)(**args)
        except ToolError as error:
            self.audit(name, f"failed_http_{error.status}")
            raise UnsafeTool("Tool failed") from None
        except Exception:
            self.audit(name, "failed")
            raise UnsafeTool("Tool failed") from None
        self.audit(name, "returned")
        return result
