import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from agent import MyAgent
from budget import CAP, UNIT, Budget, BudgetUnreconciled, units
from config import Config
from preflight_openai import PER_ATTEMPT_BOUND
from scripts.serve_assessment import AssessmentTriage, bind_run, serve_assessment
from test_openai_preflight import response


class AssessmentLauncherTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.budget_path = self.root / "budget.db"
        self.client = Mock()
        self.client.send_body.return_value = response(service_tier="default")
        self.journal = []

    def agent(self, opening="0.037475"):
        self.receipt = Budget.create_reconciled(self.budget_path, opening_myr=opening).receipt
        triage = AssessmentTriage(
            run_id="authored-fixture", sender=self.client, budget_path=self.budget_path,
            load_receipt=lambda: self.receipt, save_receipt=lambda receipt: setattr(self, "receipt", receipt),
            journal=self.journal.append,
        )
        return MyAgent(Config(self.root / "agent.db"), live_model=triage)

    def turn(self, app, case="case-fixture", **extra):
        return app.message_http({
            "case_id": case, "case_token": "fixture-token-" + case,
            "sim_time": "2026-12-12T10:00:00", "turn": 1, "language_hint": "en",
            "text": "I was scammed. Email someone@example.invalid OTP 725913.", **extra,
        })

    def balance(self):
        return Budget(self.budget_path, expected_receipt=self.receipt).reconciled_balance()

    def assert_handover(self, value):
        self.assertIn("H-09", value["handover"]["summary"]["evidence"]["rules"])
        self.assertEqual(value["handover"]["summary"]["actions"]["executed"], [])

    def test_reaching_global_ceiling_stops_before_dispatch(self):
        bound = (units(PER_ATTEMPT_BOUND) + units(UNIT)) * UNIT
        app = self.agent(CAP - bound)
        self.assert_handover(self.turn(app))
        self.assertEqual(self.balance(), CAP - bound)
        self.client.send_body.assert_not_called()

    def test_assessment_envelope_stops_before_dispatch(self):
        app = self.agent()
        budget = Budget(self.budget_path, expected_receipt=self.receipt)
        budget.reserve("assessment-prior", "1.099", UNIT)
        budget.settle("assessment-prior", "1.099")
        self.receipt = budget.receipt
        self.assert_handover(self.turn(app))
        self.client.send_body.assert_not_called()

    def test_timeout_keeps_reservation_and_stops_later_attempts(self):
        app = self.agent()
        self.client.send_body.side_effect = TimeoutError("fixture timeout")
        self.assert_handover(self.turn(app))
        with self.assertRaises(BudgetUnreconciled):
            self.balance()
        self.assert_handover(self.turn(app, "case-two"))
        self.assertEqual([row["event"] for row in self.journal], ["dispatch_reserved", "unreconciled"])
        self.client.send_body.assert_called_once()

    def test_invalid_output_hands_over_after_settling_reported_usage(self):
        app = self.agent()
        self.client.send_body.return_value = response(
            service_tier="default", content={"type": "output_text", "text": "not structured"})
        self.assert_handover(self.turn(app))
        self.assertGreater(self.balance(), UNIT * 37475)
        self.assertEqual([row["event"] for row in self.journal],
                         ["dispatch_reserved", "usage_received", "settled"])
        payload = json.loads(self.client.send_body.call_args.args[0])
        self.assertEqual(payload["model"], "gpt-6-luna")
        self.assertFalse(payload["store"])
        self.assertNotIn("725913", str(payload))
        self.assertNotIn("someone@example.invalid", str(payload))
        self.assertNotIn("case-fixture", str(self.journal))
        self.assertEqual(app.model_mode, "live-assessment-shadow")

    def test_model_off_bypasses_reservation_and_client(self):
        app = self.agent()
        self.assert_handover(self.turn(app, model_available=False))
        self.assertEqual(self.balance(), UNIT * 37475)
        self.assertEqual(self.journal, [])
        self.client.send_body.assert_not_called()

    def test_cli_gate_and_assessment_run_binding(self):
        with patch("scripts.serve_assessment.assessment_sender") as sender:
            with self.assertRaises(ValueError):
                serve_assessment("fixture", approval="code only", port=9018)
            sender.assert_not_called()
        bind_run(self.root, "fixture")
        bind_run(self.root, "fixture")
        with self.assertRaises(ValueError):
            bind_run(self.root, "another")

    def test_practice_token_cannot_start_the_assessment_listener(self):
        shared = "fixture-practice-token-012345678901"
        config = {"SIM_TOKEN": shared, "ASSESSMENT_SIM_TOKEN": shared}
        with (patch("scripts.serve_assessment.setting", side_effect=lambda name, default="": config.get(name, default)),
              patch("scripts.serve_assessment.assessment_sender") as sender,
              patch("scripts.serve_assessment.serve") as listener):
            with self.assertRaisesRegex(ValueError, "distinct from the practice token"):
                serve_assessment("fixture", approval="approve paid run", port=9018)
            sender.assert_not_called()
            listener.assert_not_called()
