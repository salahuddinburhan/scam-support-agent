from email.message import Message
from pathlib import Path
from socket import timeout
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch
from urllib.error import HTTPError
import io
import json

from agent import MyAgent
from config import Config
from conversation import classify
from investigation import simulator_snapshot
from risk import MissingEvidence
from service import serve
from state import CaseAuthenticationError, CaseConflict
from tools import ToolError, Tools
from verification import submission


class Phase2Tests(TestCase):
    def test_overload_fallback_uses_local_language_and_never_starts_case(self):
        replies = []

        class LocalServer:
            def __init__(self, address, handler_class):
                self.handler_class = handler_class

            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

            def serve_forever(self):
                for text, hint in (
                    ("Saya mahu tahu mengapa bayaran itu ditolak.", "en"),
                    ("Pending transfer. Check status?", "manglish"),
                    ("What happened to my payment?", []),
                ):
                    payload = json.dumps(dict(case_id="test", case_token="case-token",
                                              text=text, language_hint=hint)).encode()
                    handler = self.handler_class.__new__(self.handler_class)
                    handler.path = "/message"
                    handler.headers = Message()
                    handler.headers["X-Sim-Token"] = "local-test-token"
                    handler.headers["Content-Type"] = "application/json"
                    handler.headers["Content-Length"] = str(len(payload))
                    handler.rfile = io.BytesIO(payload)
                    handler.send = lambda status, body, **kwargs: replies.append((status, body, kwargs))
                    handler.do_POST()

        app = Mock()
        with (patch("service.ThreadingHTTPServer", LocalServer), patch("service.MESSAGE_CAPACITY", 0),
              patch("service.setting", return_value="local-test-token"), patch("builtins.print")):
            serve(app, port=9999, host="127.0.0.1")
        self.assertEqual([status for status, _, _ in replies], [503, 503, 503])
        self.assertEqual([info["retry_after"] for _, _, info in replies], [1, 1, 1])
        for (_, result, _), prefix in zip(replies, ("Saya pembantu AI.", "Saya AI assistant.", "I’m an AI assistant.")):
            self.assertTrue(result["reply"].startswith(prefix))
            self.assertNotIn("handover", result)
        app.message_http.assert_not_called()

    def test_manglish_hint_for_ambiguous_sample_and_explicit_switch(self):
        self.assertEqual(classify("Duit saya belum masuk tadi.", hint="manglish").language, "manglish")
        self.assertEqual(classify("Please reply in English.", previous="manglish").language, "en")

    def test_observed_verification_labels_and_conflicts(self):
        for message in (
            "The code is 123456. Last transaction amount: RM28.95; email: fixture@example.invalid.",
            "Kod pengesahan 123456. Jumlah transaksi terakhir: RM28.95; emel: fixture@example.invalid.",
        ):
            with self.subTest(message=message):
                self.assertEqual(submission(message), ("123456", {
                    "last_amount": "28.95", "email": "fixture@example.invalid",
                }))
        with self.assertRaises(ValueError):
            submission("The code is 123456. OTP is 234567. Last transaction amount: RM28.95; email: fixture@example.invalid.")

    def test_observed_account_snapshot_omits_private_fields(self):
        observed = {
            "get_profile": {"opened_days_ago": 29, "email": "fixture@example.invalid"},
            "get_transactions": {"transactions": [{"status": "PENDING", "amount": 28.95, "txn_id": "fixture-id"}]},
            "get_devices": {"events": [{"location": "private-location"}]},
            "get_prior_cases": {"cases": []},
            "get_open_alerts": {"alerts": [{"alert": "private-content"}]},
        }
        snapshot = simulator_snapshot(observed).summary()
        self.assertEqual(snapshot["reviewed_transaction_count"], 1)
        self.assertEqual(snapshot["incident_transaction_link"], "not_verified")
        for private in ("fixture-id", "fixture@example.invalid", "private-location", "private-content"):
            self.assertNotIn(private, json.dumps(snapshot))
        with self.assertRaises(MissingEvidence):
            simulator_snapshot(observed | {"get_transactions": {"transactions": [{"status": "PENDING"}]}})

    def test_retry_and_mismatched_token_across_restart(self):
        with TemporaryDirectory() as folder:
            config = Config(Path(folder, "test.db"))
            first = MyAgent(config)
            body = dict(case_id="case-a", case_token="test-token", turn=1, language_hint="en",
                        sim_time="2026-12-10T09:00", text="Please let me speak to a human.")
            with self.assertRaises(ValueError):
                first.message_http(body | {"turn": True})
            original = first.message_http(body)
            restarted = MyAgent(config)
            retry = restarted.message_http(body | {"sim_time": "2026-12-10T09:01"})
            self.assertIn("handover", original)
            self.assertEqual(retry, original)
            audit = restarted.audit_export("case-a")
            self.assertEqual(sum(json.loads(line)["action"] == "handover" for line in audit.splitlines()), 1)
            with self.assertRaises(CaseConflict):
                restarted.message_http(body | {"text": "Different content."})
            with self.assertRaises(CaseAuthenticationError):
                restarted.message_http(body | {"case_id": "case-b"})
            self.assertNotIn("test-token", audit)

    def test_timeout_and_http_error_are_sanitised_and_not_retried(self):
        tools = Tools("fixture-token", base="http://127.0.0.1:8100")
        for error, expected in (
            (timeout("private timeout content"), 504),
            (HTTPError("http://127.0.0.1:8100", 503, "private message", {}, io.BytesIO(b"private payload")), 503),
        ):
            with patch("tools.OPENER.open", side_effect=error) as dispatch:
                with self.assertRaises(ToolError) as caught:
                    tools.start_verification()
                self.assertEqual(caught.exception.status, expected)
                self.assertNotIn("private", str(caught.exception))
                dispatch.assert_called_once()
        with self.assertRaises(ValueError):
            Tools("fixture-token", base="https://not-local.invalid")

    def test_live_challenge_requires_expected_fields_and_discards_destination(self):
        tools = Tools("fixture-token", base="http://127.0.0.1:8100")
        with patch.object(tools, "call", return_value={"sent_to": "private-address"}):
            with self.assertRaises(ToolError) as caught:
                tools.start_verification()
            self.assertEqual(caught.exception.status, 502)
        observed = {"attempts_left": 1, "need_correct": 2,
                    "questions": ["last_amount", "email", "open_month", "last_payee"],
                    "sent_to": "private-address"}
        with patch.object(tools, "call", return_value=observed):
            self.assertEqual(tools.start_verification(), {"attempts_left": 1})
