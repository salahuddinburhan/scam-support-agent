from dataclasses import replace
from datetime import datetime, timedelta
from decimal import Decimal
import json
from pathlib import Path
import unittest

from risk import Evidence, Exposure, MissingEvidence, assess


POLICY = json.loads((Path(__file__).resolve().parents[1] / "agent_skeleton/policy/v1.yaml").read_text())


class RiskTests(unittest.TestCase):
    now = datetime(2026, 12, 10, 9)

    def setUp(self):
        self.base = Evidence((), self.now - timedelta(days=30), False, None, False, False, None, False)

    def test_tier_boundaries_and_deduplication(self):
        for amount, tier in (("99.99", 0), ("100", 1), ("999.99", 1), ("1000", 2), ("4999.99", 2), ("5000", 3)):
            with self.subTest(amount=amount):
                item = Exposure("a", Decimal(amount), "pending")
                result = assess(replace(self.base, exposures=(item, item)), self.now, POLICY)
                self.assertEqual((result.amount, result.tier), (Decimal(amount), tier))

    def test_all_factors_and_windows(self):
        evidence = Evidence((Exposure("a", Decimal("200"), "lost"),), self.now - timedelta(days=29), True,
                            self.now - timedelta(hours=24), True, True, self.now - timedelta(days=90), True)
        result = assess(evidence, self.now, POLICY)
        self.assertEqual((result.score, result.band, len(result.factors)), (12, "high", 9))
        self.assertEqual(assess(self.base, self.now, POLICY).score, 0)
        expired = replace(self.base, device_or_location_change_at=self.now - timedelta(hours=24, seconds=1),
                          prior_scam_at=self.now - timedelta(days=90, seconds=1))
        self.assertEqual(assess(expired, self.now, POLICY).score, 0)

    def test_conflicting_or_missing_evidence(self):
        item = Exposure("a", Decimal(20), "pending")
        for evidence in (None, replace(self.base, exposures=(item, replace(item, status="lost")))):
            with self.assertRaises(MissingEvidence):
                assess(evidence, self.now, POLICY)
