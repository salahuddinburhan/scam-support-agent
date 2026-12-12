import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock
from urllib.error import HTTPError

from agent import MyAgent
from budget import BudgetExceeded, BudgetUnreconciled
from config import Config
from conversation import classify
from model import Intent, ModelUnavailable
from preflight_cases import PILOT_CASES
from preflight_openai import (MODEL, OUTPUT_LIMIT, RESPONSES_PATH, TIMEOUT, ResponsesRehearsal,
                              parse_envelope, request_body)


def response(*, content=None, **overrides):
    if content is None:
        content = {"type": "output_text", "text": json.dumps({
            "language": "en", "intent": "scam", "confidence": 0.9, "signals": [],
        })}
    result = {"object": "response", "model": MODEL, "status": "completed",
              "output": [{"type": "reasoning", "summary": []},
                         {"type": "message", "role": "assistant", "status": "completed", "content": [content]}],
              "usage": {"input_tokens": 390, "input_tokens_details": {"cached_tokens": 20},
                        "output_tokens": 100, "output_tokens_details": {"reasoning_tokens": 8}}}
    result.update(overrides)
    return json.dumps(result).encode()


class OpenAIPreflightTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name)
        self.ledger = self.path / "fixture.db"
        self.fake = Mock(return_value=response())
        self.rehearsal = ResponsesRehearsal(self.fake, self.ledger)

    def test_fixed_schema_safe_settings_and_usage(self):
        result = self.rehearsal.simulate("fixture", pilot_index=0)
        route, body, timeout = self.fake.call_args.args
        self.assertEqual((route, timeout), (RESPONSES_PATH, TIMEOUT))
        payload = json.loads(body)
        self.assertEqual(set(payload), {"model", "instructions", "input", "store", "reasoning",
                                        "max_output_tokens", "text", "background", "service_tier"})
        self.assertEqual(payload["model"], MODEL)
        self.assertIs(payload["store"], False)
        self.assertIs(payload["background"], False)
        self.assertEqual(payload["service_tier"], "default")
        self.assertTrue(payload["text"]["format"]["strict"])
        self.assertEqual(payload["reasoning"], {"effort": "none"})
        self.assertEqual(payload["max_output_tokens"], OUTPUT_LIMIT)
        self.assertEqual(payload["input"], PILOT_CASES[0].text)
        self.assertEqual((result.usage.input_tokens, result.usage.cached_input_tokens,
                          result.usage.output_tokens, result.usage.reasoning_tokens), (390, 20, 100, 8))
        self.assertEqual(result.interpretation.intent, Intent.SCAM)
        self.assertNotIn(PILOT_CASES[0].text, repr(result))

    def test_all_pilot_examples_are_selected_by_index_and_labels_stay_local(self):
        self.assertEqual(len(PILOT_CASES), 12)
        for index, case in enumerate(PILOT_CASES):
            payload = json.loads(request_body(pilot_index=index))
            self.assertEqual(payload["input"], case.text)
        for bad in ("arbitrary customer text", True, -1, 12):
            with self.subTest(bad=bad), self.assertRaises(ModelUnavailable):
                request_body(pilot_index=bad)
        with self.assertRaises(ModelUnavailable):
            request_body(context={"user_text": "arbitrary customer text"})

    def test_case_context_cannot_leak_identifiers_or_secrets(self):
        private = ("otp 092817", "fake-secret-key-77201", "fictional-name-439",
                   "privacy.fixture@example.invalid", "tx-fixture-private-006", "1800234967")
        raw = "My transfer was declined. " + " ".join(private)
        payload = json.loads(request_body(context=classify(raw)))
        self.assertEqual(set(json.loads(payload["input"])), {"language", "intent", "signals"})
        case_token = "case-token-private-525"
        case_key = "canary-case"
        seen = []

        class OfflineFixture:
            def complete(self, system, context):
                del system
                seen.append(request_body(context=context))
                return '{"language":"en","intent":"failed_payment","confidence":0.9,"signals":[]}'

        agent = MyAgent(Config(self.path / "agent.db"), mock=OfflineFixture())
        agent.message_http({"case_id": case_key, "case_token": case_token, "sim_time": "2026-12-11T09:00",
                            "turn": 1, "text": raw, "language_hint": "en"})
        self.assertTrue(seen)
        audit = agent.audit_export(case_key)
        for value in (*private, case_token):
            self.assertNotIn(value, payload["input"])
            self.assertNotIn(value, audit)
            self.assertNotIn(value.encode(), seen[0])
        self.assertNotIn(case_key.encode(), seen[0])

    def test_refusal_incomplete_and_tool_response_have_billed_safe_fallback(self):
        for index, raw in enumerate((
            response(content={"type": "refusal", "refusal": "untrusted body"}),
            response(status="incomplete"),
            response(output=[{"type": "function_call", "name": "place_hold"}]),
            response(content={"type": "output_text", "text": '{"confidence":true}'}),
        )):
            self.fake.return_value = raw
            result = self.rehearsal.simulate(str(index), pilot_index=index)
            self.assertEqual(result.outcome, "handover")
            self.assertIsNotNone(result.usage)
            self.assertGreater(result.projected_charge_myr, 0)
            self.assertNotIn("untrusted body", repr(result))
        with sqlite3.connect(self.ledger) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM api_budget WHERE settled IS NOT NULL").fetchone()[0], 4)

    def test_timeout_http_error_and_invalid_usage_hold_reservation_without_retry(self):
        outcomes = (TimeoutError("private exception payload"),
                    HTTPError("https://example.invalid", 429, "private HTTP payload", None, None),
                    response(usage=None))
        for n, outcome in enumerate(outcomes):
            fake = Mock(side_effect=outcome) if isinstance(outcome, OSError) else Mock(return_value=outcome)
            path = self.path / f"fixture-{n}.db"
            harness = ResponsesRehearsal(fake, path)
            result = harness.simulate("uncertain", pilot_index=0)
            self.assertEqual(result.outcome, "unreconciled_transport")
            self.assertNotIn("private", repr(result))
            with self.assertRaises(BudgetUnreconciled):
                harness.simulate("retry", pilot_index=0)
            fake.assert_called_once()
            with sqlite3.connect(path) as db:
                reserved, settled = db.execute("SELECT reserved, settled FROM api_budget").fetchone()
                self.assertGreater(reserved, 0)
                self.assertIsNone(settled)

    def test_pre_dispatch_budget_block_and_overrun_reconciliation(self):
        with self.assertRaises(BudgetExceeded):
            self.rehearsal.simulate("blocked", pilot_index=0, assessed_run_reserve="4.999")
        self.fake.assert_not_called()
        self.fake.return_value = response(usage={"input_tokens": 1500, "output_tokens": 1})
        with self.assertRaises(BudgetExceeded):
            self.rehearsal.simulate("over-limit", pilot_index=0)
        with self.assertRaises(BudgetUnreconciled):
            self.rehearsal.simulate("next", pilot_index=1)
        self.fake.assert_called_once()

    def test_reporting_optional_details_and_rejecting_invalid_shapes(self):
        _, usage = parse_envelope(response(usage={"input_tokens": 30, "output_tokens": 20}))
        self.assertIsNone(usage.cached_input_tokens)
        self.assertIsNone(usage.reasoning_tokens)
        for raw in (response(model="different"), b"x" * 65537,
                    response(usage={"input_tokens": 30, "output_tokens": 20,
                                    "input_tokens_details": {"cached_tokens": 31}})):
            with self.subTest(), self.assertRaises(ModelUnavailable):
                parse_envelope(raw)

    def test_mock_provider_refusal_has_h09_handover_on_normal_agent_path(self):
        self.fake.return_value = response(content={"type": "refusal", "refusal": "fixture private refusal"})
        rehearsal = self.rehearsal

        class RefusalFixture:
            def complete(self, system, context):
                del system
                result = rehearsal.simulate("refusal", context=context)
                if result.outcome == "handover":
                    raise ModelUnavailable("Provider unavailable")
                raise AssertionError("Expected the fixture refusal")

        agent = MyAgent(Config(self.path / "fallback.db"), mock=RefusalFixture())
        result = agent.message_http({
            "case_id": "fallback-case", "case_token": "fallback-token", "sim_time": "2026-12-11T09:00",
            "turn": 1, "text": "I was tricked into transferring money in a scam.", "language_hint": "en",
        })
        self.assertIn("H-09", result["handover"]["summary"]["evidence"]["rules"])
        self.assertNotIn("fixture private refusal", agent.audit_export("fallback-case"))
        self.assertNotIn("fixture private refusal", repr(result))
        self.fake.assert_called_once()
