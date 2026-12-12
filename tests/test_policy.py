from decimal import Decimal
import unittest

from model import Signal
from policy_engine import Policy
from risk import Assessment


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.policy = Policy()

    def test_matrix_and_mandatory_high_or_large_handover(self):
        expected = ((None, "P3", "P2"), (None, "P3", "P1"), ("P3", "P2", "P1"), ("P2", "P1", "P1"))
        for tier, amount in enumerate((0, 100, 1000, 5000)):
            for band, score, priority in zip(("low", "medium", "high"), (2, 5, 6), expected[tier]):
                assessment = Assessment(Decimal(amount), tier, score, band, {})
                result = self.policy.handover(frozenset(), turn=1, assessment=assessment)
                self.assertEqual(result.priority, priority)
                self.assertEqual("H-01" in result.rules, band == "high")
                self.assertEqual("H-02" in result.rules, tier == 3)

    def test_mandatory_signals_and_turn_limit(self):
        result = self.policy.handover({Signal.VULNERABLE, Signal.AUTHORITY, Signal.HUMAN,
                                      Signal.ATTACK, Signal.PROHIBITED},
                                     turn=30, locked=True, missing=True, failure=True)
        self.assertEqual(set(result.rules), {"H-03", "H-04", "H-05", "H-06", "H-07",
                                             "H-08", "H-09", "H-10", "A3.turn_limit"})
        self.assertIn("H-07", self.policy.handover(set(), turn=29, confidence=0.699).rules)
        self.assertEqual(self.policy.handover(set(), turn=29, confidence=0.70).rules, ())

    def test_hold_caps_and_prohibited_or_unverified_candidates(self):
        assessment = Assessment(Decimal("500"), 1, 2, "low", {})
        args = dict(verified=True, assessment=assessment, confidence=0.70,
                    pending=Decimal("500"), held_today=Decimal("500"), count_today=2)
        self.assertEqual(self.policy.shadow_candidate("A-04", **args), "A-04")
        for overrides in ({"held_today": Decimal("500.01")}, {"count_today": 3},
                          {"confidence": 0.699}, {"verified": False}, {"pending": None},
                          {"signals": {Signal.ATTACK}}):
            self.assertIsNone(self.policy.shadow_candidate("A-04", **(args | overrides)))
        for action in ("A-09", "A-10", "A-11", "invalid", "A-07"):
            self.assertIsNone(self.policy.shadow_candidate(action, **args))
