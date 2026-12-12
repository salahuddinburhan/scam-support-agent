import unittest

from gateway import Gateway, UnsafeTool
from state import CaseState
from verification import check, start, submission


class FixtureTools:
    def __init__(self, results):
        self.results = iter(results)

    def start_verification(self):
        return {}

    def check_verification(self, otp, answers):
        return next(self.results)


class VerificationTests(unittest.TestCase):
    def setUp(self):
        self.events = []
        self.state = CaseState()
        self.details = submission("OTP: 824637; email: person@example.invalid; last_payee: A Person")

    def gateway(self, results):
        return Gateway(FixtureTools(results), self.state, lambda *event: self.events.append(event))

    def test_verified_status_and_secret_free_audit(self):
        gateway = self.gateway([{"verified": True, "attempts_left": 2}])
        start(gateway, self.state)
        check(gateway, self.state, self.details)
        self.assertTrue(self.state.verified)
        self.assertNotIn("824637", repr(self.events))
        self.assertNotIn("person@example.invalid", repr(self.events))

    def test_two_failures_lock_and_conflicting_fields(self):
        gateway = self.gateway([{"verified": False, "attempts_left": count} for count in (1, 0)])
        start(gateway, self.state)
        check(gateway, self.state, self.details)
        check(gateway, self.state, self.details)
        self.assertEqual(self.state.attempts_left, 0)
        with self.assertRaises(UnsafeTool):
            check(gateway, self.state, self.details)
        with self.assertRaises(ValueError):
            submission("otp: 123; otp: 123")

    def test_pre_verification_investigation_and_mutations_are_denied(self):
        gateway = self.gateway([])
        with self.assertRaises(UnsafeTool):
            gateway.call("get_transactions")
        self.state.verified = True
        for name in ("place_hold", "propose_action", "get_payee_risk"):
            with self.assertRaises(UnsafeTool):
                gateway.call(name)
