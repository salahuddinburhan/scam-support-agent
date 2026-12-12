from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from agent import MyAgent
from config import Config
from state import CaseConflict
from tools import ToolError

HUMAN = "I want to speak to a human."


class Desk:
    """Models the observed simulator: one ticket per key, and any tool call is recorded."""

    def __init__(self, error=None):
        self.calls = []
        self.tickets = {}
        self.error = error

    def __call__(self, token):
        return self

    def escalate(self, priority, summary, reason="", idempotency_key=None):
        self.calls.append(("escalate", idempotency_key))
        if self.error:
            raise ToolError(self.error, "fixture")
        return {"ticket_id": self.tickets.setdefault(idempotency_key, f"H-{len(self.tickets) + 1}")}

    def __getattr__(self, name):
        def other(*args, **kwargs):
            self.calls.append((name, None))
            raise AssertionError(name)
        return other


class HandoverReplayTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.config = Config(Path(directory.name, "state.db"))
        self.desk = Desk()

    def agent(self, desk=None):
        return MyAgent(self.config, tools_factory=desk or self.desk)

    def send(self, agent, turn=1, text=HUMAN, case="case-a", token="token-a"):
        return agent.message(dict(case_id=case, case_token=token, text=text, turn=turn,
                                  sim_time="2026-12-10T09:00"), strict=True)

    def test_lost_response_then_identical_retry_and_next_turn(self):
        agent = self.agent()
        original = self.send(agent)
        self.assertEqual(self.send(agent), original)
        # The observed retry form: a new turn number with the same text.
        self.assertEqual(self.send(agent, turn=2), original)
        self.assertEqual(self.send(agent, turn=3, text="Hello? Anyone there?"), original)
        self.assertEqual([name for name, _ in self.desk.calls], ["escalate"])
        self.assertEqual(len(self.desk.tickets), 1)

    def test_retry_after_restart(self):
        original = self.send(self.agent())
        resumed = self.agent()
        self.assertEqual(self.send(resumed), original)
        self.assertEqual(self.send(resumed, turn=2), original)
        self.assertEqual(len(self.desk.calls), 1)
        self.assertEqual(resumed.state.delivery("case-a"), ("confirmed", "H-1"))

    def test_concurrent_identical_requests(self):
        agents = [self.agent(), self.agent()]
        with ThreadPoolExecutor(max_workers=2) as pool:
            first, second = pool.map(self.send, agents)
        self.assertEqual(first, second)
        self.assertIn("handover", first)
        self.assertEqual(len(self.desk.calls), 1)

    def test_conflicting_content_is_rejected(self):
        agent = self.agent()
        self.send(agent)
        with self.assertRaises(CaseConflict):
            self.send(agent, text="Something else")
        self.assertEqual(len(self.desk.calls), 1)

    def test_confirmed_unconfirmed_and_failed_delivery(self):
        for number, (error, status) in enumerate(((None, "confirmed"), (503, "unconfirmed"), (504, "unconfirmed"),
                                                  (502, "unconfirmed"), (409, "failed"), (401, "failed"))):
            with self.subTest(error=error):
                desk = Desk(error)
                agent = self.agent(desk)
                case, token = f"case-{number}", f"token-{number}"
                response = self.send(agent, case=case, token=token)
                self.assertIn("handover", response)
                self.assertEqual(agent.state.delivery(case)[0], status)
                self.assertEqual(self.send(agent, case=case, token=token), response)
                self.assertEqual(len(desk.calls), 1)
                for claim in ("received", "has taken"):
                    self.assertNotIn(claim, response["reply"])

    def test_crash_before_delivery_still_replays_the_handover(self):
        original = self.send(MyAgent(self.config))  # No tool client stands for a stop before delivery.
        resumed = self.agent()
        self.assertEqual(self.send(resumed), original)
        self.assertEqual(resumed.state.delivery("case-a"), ("unconfirmed", None))
        self.assertEqual(self.desk.calls, [])

    def test_cases_are_isolated_and_audit_stays_consistent(self):
        agent = self.agent()
        first = self.send(agent)
        second = self.send(agent, case="case-b", token="token-b",
                           text="I want to report this to the police.")
        self.assertNotEqual(first["handover"], second["handover"])
        self.assertEqual(len({key for _, key in self.desk.calls}), 2)
        with self.assertRaises(CaseConflict):
            self.send(agent, turn=2, token="token-b")
        self.assertEqual(self.send(agent, turn=2), first)
        export = agent.audit_export("case-a")
        self.assertEqual(export.count('"action":"handover",'), 1)
        self.assertEqual(export.count('"action":"handover_replayed"'), 1)
        self.assertNotIn("case-b", export)
        self.assertNotIn("token-a", agent.audit_export())
        self.assertEqual(agent.audit_verify(), {"ok": True})


if __name__ == "__main__":
    unittest.main()
