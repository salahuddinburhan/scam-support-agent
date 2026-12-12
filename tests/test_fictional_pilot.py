from dataclasses import replace
from datetime import date
from decimal import Decimal
from email.message import Message
import io
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock
from urllib.error import HTTPError

from budget import Budget, BudgetExceeded, BudgetUnreconciled
from fictional_pilot import ATTEMPT_COUNT, PILOT_LIMIT, PilotBlocked, VerifiedProject, _NoRedirect, _ScopedSender, run_pilot
from preflight_cases import PILOT_CASES
from preflight_openai import MODEL, RESPONSE_LIMIT, TIMEOUT
from test_openai_preflight import response


def fake_response(raw=None):
    stream = io.BytesIO(response(service_tier="default") if raw is None else raw)
    stream.status = 200
    stream.headers = Message()
    stream.headers["Content-Type"] = "application/json"
    return stream


class PilotTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "scratch.db"
        self.budget = Budget.create_reconciled(self.path, opening_myr=0)
        self.receipt = self.budget.receipt
        self.project = VerifiedProject(
            "proj_fixture", "global", True, "assume_standard", date(2026, 12, 11),
            "fixture privacy", "fixture transfer", "fixture authorisation", "fixture billing", "fixture pricing",
            (410,) * ATTEMPT_COUNT, Decimal("4.1303"), Decimal("1.08"),
        )
        self.secret = "fictional-auth-fixture"
        self.rows = []
        self.http = Mock()
        self.http.open.side_effect = lambda *args, **kwargs: fake_response()

    def save_receipt(self, receipt):
        self.receipt = receipt

    def run_fixture(self, project=None, save=None):
        return run_pilot(self.project if project is None else project, budget_path=self.path,
                         load_receipt=lambda: self.receipt, save_receipt=save or self.save_receipt,
                         credential=self.secret, record=self.rows.append, opener=self.http)

    def test_sequential_sender_reserves_before_all_twelve_and_prevents_replay(self):
        observed = []

        def open_fake(request, *, timeout):
            self.assertEqual(timeout, TIMEOUT)
            self.assertEqual(request.full_url, "https://api.openai.com/v1/responses")
            self.assertEqual(request.get_method(), "POST")
            self.assertEqual(request.get_header("Authorization"), f"Bearer {self.secret}")
            self.assertEqual(request.get_header("Openai-project"), "proj_fixture")
            decoded = json.loads(request.data)
            self.assertEqual(decoded["input"], PILOT_CASES[len(observed)].text)
            self.assertEqual(decoded["model"], MODEL)
            self.assertIs(decoded["store"], False)
            self.assertIs(decoded["background"], False)
            self.assertEqual(decoded["service_tier"], "default")
            self.assertNotIn(self.secret.encode(), request.data)
            self.assertNotIn("tools", decoded)
            with sqlite3.connect(self.path) as db:
                rows = db.execute("SELECT reserved,settled FROM api_budget").fetchall()
                self.assertEqual(len(rows), len(observed) + 1)
                self.assertIsNone(rows[-1][1])
                self.assertLessEqual(sum(reserve for reserve, _ in rows), int(PILOT_LIMIT * 1_000_000))
            observed.append(decoded["input"])
            return fake_response()

        self.http.open.side_effect = open_fake
        self.assertEqual(self.run_fixture(), "complete")
        self.assertEqual(len(observed), ATTEMPT_COUNT)
        self.assertEqual(len(self.rows), ATTEMPT_COUNT)
        self.assertTrue(all(row["valid_structure"] for row in self.rows))
        self.assertNotIn(self.secret, repr(self.rows))
        self.assertNotIn(PILOT_CASES[0].text, repr(self.rows))
        # 8 reasoning tokens are included in the 100 billed output tokens.
        self.assertEqual(self.rows[0]["usage"]["reasoning_tokens"], 8)
        self.assertEqual(Decimal(self.rows[0]["estimated_charge_myr"]),
                         (370 * Decimal(".125") + 20 * Decimal(".01") + 100 * Decimal(".50"))
                         / 1_000_000 * Decimal("4.1303") * Decimal("1.08"))
        with self.assertRaises(BudgetUnreconciled):
            self.run_fixture()
        self.assertEqual(self.http.open.call_count, ATTEMPT_COUNT)

    def test_missing_privacy_evidence_or_unverified_count_blocks_network(self):
        for project in (replace(self.project, sharing_disabled=False), replace(self.project, retention="unknown"),
                        replace(self.project, region="unverified"), replace(self.project, transfer_evidence=""),
                        replace(self.project, authorisation_evidence=""),
                        replace(self.project, counted_inputs=(1025,) * ATTEMPT_COUNT)):
            with self.subTest(), self.assertRaises(PilotBlocked):
                self.run_fixture(project)
        self.http.open.assert_not_called()

    def test_unavailable_receipt_pending_reservation_and_unconfirmed_save_block_network(self):
        receipt = self.receipt
        self.receipt = "0" * 64
        with self.assertRaises(BudgetUnreconciled):
            self.run_fixture()
        self.receipt = receipt
        with self.assertRaises(BudgetUnreconciled):
            self.run_fixture(save=lambda _: None)
        with self.assertRaises(BudgetUnreconciled):
            self.run_fixture()
        self.http.open.assert_not_called()

    def test_http_timeout_and_redirect_do_not_retry_or_expose_provider_body(self):
        self.http.open.side_effect = HTTPError("https://example.invalid", 429, "sensitive marker", None,
                                              io.BytesIO(b"private provider body"))
        self.assertEqual(self.run_fixture(), "unreconciled")
        self.assertEqual(self.rows[0]["error"], "Pilot HTTP 429")
        self.assertNotIn("private provider body", repr(self.rows))
        self.assertNotIn("sensitive marker", repr(self.rows))
        with self.assertRaises(BudgetUnreconciled):
            self.run_fixture()
        self.http.open.assert_called_once()
        self.assertIsNone(_NoRedirect().redirect_request(None, None, 302, "", {}, "https://example.invalid"))

    def test_bounded_response_and_timeout_stop_after_one_attempt(self):
        self.http.open.side_effect = lambda *args, **kwargs: fake_response(b"x" * (RESPONSE_LIMIT + 1))
        self.assertEqual(self.run_fixture(), "unreconciled")
        self.http.open.assert_called_once()
        with TemporaryDirectory() as folder:
            self.path = Path(folder) / "scratch.db"
            self.receipt = Budget.create_reconciled(self.path, opening_myr=0).receipt
            self.http.reset_mock()
            self.http.open.side_effect = TimeoutError("private timeout")
            self.assertEqual(self.run_fixture(), "unreconciled")
            self.http.open.assert_called_once()
            self.assertNotIn("private timeout", repr(self.rows))

    def test_refusal_remains_billed_and_does_not_echo_refusal_text(self):
        first = response(content={"type": "refusal", "refusal": "fixture private refusal"}, service_tier="default")
        self.http.open.side_effect = [fake_response(first)] + [fake_response() for _ in range(11)]
        self.assertEqual(self.run_fixture(), "complete")
        self.assertEqual(self.rows[0]["failure"], "refusal")
        self.assertFalse(self.rows[0]["valid_structure"])
        self.assertGreater(Decimal(self.rows[0]["estimated_charge_myr"]), 0)
        self.assertNotIn("fixture private refusal", repr(self.rows))

    def test_unexpected_billed_service_tier_stops_and_retains_reservation(self):
        self.http.open.side_effect = lambda *args, **kwargs: fake_response(response(service_tier="priority"))
        self.assertEqual(self.run_fixture(), "unreconciled")
        self.assertEqual(self.rows[0]["error"], "Provider did not confirm Standard service tier")
        self.http.open.assert_called_once()
        with self.assertRaises(BudgetUnreconciled):
            self.run_fixture()

    def test_project_scoped_credential_counts_exact_fictional_input_without_project_override(self):
        self.http.open.side_effect = None
        self.http.open.return_value = fake_response(b'{"object":"response.input_tokens","input_tokens":275}')
        verified = replace(self.project, project_id=None)
        scoped = _ScopedSender(verified, "sk-proj-fictional-fixture", opener=self.http)
        self.assertEqual(scoped.count_case(0), 275)
        request = self.http.open.call_args.args[0]
        self.assertEqual(request.full_url, "https://api.openai.com/v1/responses/input_tokens")
        self.assertIsNone(request.get_header("Openai-project"))
        payload = json.loads(request.data)
        self.assertEqual(payload["input"], PILOT_CASES[0].text)
        self.assertEqual(set(payload), {"model", "input", "instructions", "reasoning", "text"})
        with self.assertRaises(PilotBlocked):
            _ScopedSender(verified, "legacy-fixture-key", opener=self.http)

    def test_existing_budget_warning_and_assessed_reserve_prevent_dispatch(self):
        self.budget.reserve("previous", Decimal("4"), Decimal(".001"))
        self.budget.settle("previous", Decimal("4"))
        self.receipt = self.budget.receipt
        with self.assertRaises(BudgetExceeded):
            self.run_fixture()
        self.http.open.assert_not_called()
        self.assertEqual(self.rows, [{"event": "budget_warning", "threshold_myr": "4"}])
