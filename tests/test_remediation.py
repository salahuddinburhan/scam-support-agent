from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
import sqlite3
import unittest

from agent import MyAgent
from budget import Budget, BudgetExceeded, BudgetUnreconciled
from config import Config
from state import CaseAuthenticationError
from test_handover import Desk


class InterruptedCaseTests(unittest.TestCase):
    def test_restarted_interrupted_turn_requests_only_one_handover(self):
        with TemporaryDirectory() as directory:
            config = Config(Path(directory, "state.db"))
            original = MyAgent(config)
            original.state.begin("interrupted", "fixture-private-token", 1)

            desk = Desk()  # Records any tool call. Only the handover ticket may be raised.

            def request(agent, turn=1, token="fixture-private-token"):
                return agent.message_http({"case_id": "interrupted", "case_token": token,
                                           "text": "Please help with my account.", "turn": turn,
                                           "sim_time": "2026-12-10T09:00"})

            agents = [MyAgent(config, tools_factory=desk) for _ in range(2)]
            with self.assertRaises(CaseAuthenticationError):
                request(agents[0], token="wrong-token")
            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(request, agents))
            handovers = [result for result in results if "handover" in result]
            self.assertEqual(len(handovers), 2)
            self.assertEqual(results[0], results[1])
            self.assertEqual(handovers[0]["handover"]["summary"]["evidence"]["rules"], ["H-09"])
            next_turn = request(MyAgent(config), turn=2)
            self.assertEqual(next_turn, handovers[0])
            self.assertEqual([name for name, _ in desk.calls], ["escalate"])
            self.assertEqual(original.audit_export("interrupted").count('"action":"handover"'), 1)


class BudgetRecoveryTests(unittest.TestCase):
    def test_unreconciled_or_missing_ledger_does_not_start_at_zero(self):
        with TemporaryDirectory() as directory:
            path = Path(directory, "budget.db")
            budget = Budget(path, expected_receipt="0" * 64)
            with self.assertRaises(BudgetUnreconciled):
                budget.reserve("new", 1, ".1")
            self.assertFalse(path.exists())
            original = Budget.create_reconciled(path, opening_myr=0)
            original.reserve("spent", "4", ".1")
            self.assertEqual(original.settle("spent", 4), (Decimal(4), True))
            with self.assertRaises(BudgetUnreconciled):
                Budget(path).reserve("new", 1, ".1")
            with self.assertRaises(BudgetExceeded):
                Budget(path, expected_receipt=original.receipt).reserve("new", "0.9", "0.1")
            with self.assertRaises(sqlite3.DatabaseError):
                Budget.create_reconciled(path, opening_myr=0)

    def test_snapshot_rollback_or_deleted_reservations_fail_receipt_check(self):
        with TemporaryDirectory() as directory:
            path = Path(directory, "budget.db")
            original = Budget.create_reconciled(path, opening_myr=0)
            old_snapshot = path.read_bytes()
            original.reserve("uncertain", "4.5", ".2")
            now = original.receipt
            with self.assertRaises(BudgetExceeded):
                Budget(path, expected_receipt=now).reserve("new", ".2", ".1")
            with sqlite3.connect(path) as db:
                db.execute("DELETE FROM api_budget")
            with self.assertRaises(BudgetUnreconciled):
                Budget(path, expected_receipt=now).reserve("new", ".1", ".1")
            path.write_bytes(old_snapshot)
            with self.assertRaises(BudgetUnreconciled):
                Budget(path, expected_receipt=now).reserve("new", ".1", ".1")
            path.write_bytes(b"unreadable database")
            with self.assertRaises(BudgetUnreconciled):
                Budget(path, expected_receipt=now).reserve("new", ".1", ".1")
