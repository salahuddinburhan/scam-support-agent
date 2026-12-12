import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from state import CaseConflict, StateStore


class StateTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name, "agent.db")
        self.store = StateStore(self.path)

    def test_state_and_reply_survive_restart_without_raw_token(self):
        state, replay = self.store.begin("case-a", "private-case-token", 1)
        self.assertIsNone(replay)
        state.language = "ms"
        self.store.finish("case-a", 1, state, {"reply": "Selamat datang"})
        reopened = StateStore(self.path)
        self.assertEqual(reopened.begin("case-a", "private-case-token", 1)[1],
                         {"reply": "Selamat datang"})
        self.assertEqual(reopened.begin("case-a", "private-case-token", 2)[0].language, "ms")
        with sqlite3.connect(self.path) as db:
            self.assertNotIn("private-case-token", "\n".join(db.iterdump()))

    def test_case_isolation_and_duplicate_reservation(self):
        self.store.begin("case-a", "private-a", 1)
        state, _ = self.store.begin("case-b", "private-b", 1)
        self.assertFalse(state.verified)
        with self.assertRaises(CaseConflict):
            self.store.begin("case-a", "private-b", 1)
        with self.assertRaises(CaseConflict):
            StateStore(self.path).begin("case-a", "private-a", 2)
