import json
from decimal import Decimal
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from budget import Budget, BudgetExceeded, estimate_myr
from model import (Intent, Language, MockModel, ModelInput, ModelUnavailable,
                   complete, interpret, validate)


class ModelTests(unittest.TestCase):
    def test_mock_and_live_block(self):
        context = ModelInput(Language.EN, Intent.SCAM, frozenset())
        self.assertEqual(interpret(context, MockModel()).intent, Intent.SCAM)
        with self.assertRaises(ModelUnavailable):
            complete("", [])

    def test_payload_and_response_schemas(self):
        with self.assertRaises(ModelUnavailable):
            ModelInput(Language.EN, "secret", frozenset())
        for confidence in (True, -1, 1.1, float("nan"), "0.7"):
            with self.subTest(confidence=confidence), self.assertRaises(ModelUnavailable):
                validate(json.dumps(dict(language="en", intent="scam", confidence=confidence, signals=[])))
        with self.assertRaises(ModelUnavailable):
            validate('{"tool":"place_hold"}')
        with self.assertRaises(ModelUnavailable):
            validate('{"language":"en","language":"ms","intent":"scam","confidence":1,"signals":[]}')

    def test_shared_budget_strict_limit_and_warning(self):
        with TemporaryDirectory() as directory:
            path = Path(directory, "test.db")
            budget = Budget.create_reconciled(path, opening_myr=0)
            budget.reserve("a", "4", "0.1")
            with self.assertRaises(BudgetExceeded):
                Budget(path, expected_receipt=budget.receipt).reserve("b", "0.8", "0.1")
            self.assertTrue(budget.settle("a", "4")[1])
            budget.reserve("b", "0.8", "0.1")
            with self.assertRaises(BudgetExceeded):
                budget.reserve("retry", "0.05", "0.05")
            self.assertEqual(estimate_myr(1_000_000, 0, 0, rates=("0.10", "0.01", "0.50"),
                                         fx="4.1483"), Decimal("0.41483"))

    def test_concurrent_reservations_cannot_allocate_the_same_balance(self):
        with TemporaryDirectory() as directory:
            budget = Budget.create_reconciled(Path(directory, "test.db"), opening_myr=0)

            def reserve(request):
                try:
                    budget.reserve(str(request), "2.4", "0.1")
                except BudgetExceeded:
                    return False
                return True

            with ThreadPoolExecutor(max_workers=2) as executor:
                self.assertEqual(sum(executor.map(reserve, range(2))), 1)
