"""Durable case identity, state and turn replay. Never stores a case token or raw text."""

from contextlib import closing, contextmanager
from dataclasses import asdict, dataclass, field
from hashlib import sha256
from hmac import compare_digest
import json
import os
from pathlib import Path
import sqlite3
from threading import Lock

from audit import write_slot


class CaseConflict(Exception):
    pass


class CaseAuthenticationError(CaseConflict):
    pass


class InterruptedTurn(CaseConflict):
    def __init__(self, state, pending):
        super().__init__("Case has an interrupted turn")
        self.state = state
        self.pending = pending


@dataclass
class CaseState:
    language: str = ""
    intent: str = "unknown"
    confidence: float = 0.0
    requested_action: str | None = None
    limit_probes: int = 0
    asked_for_intent: bool = False
    asked_for_facts: bool = False
    live_attempted: bool = False
    verification_started: bool = False
    verified: bool = False
    attempts_left: int = 2
    unusable_replies: int = 0
    closed: bool = False
    facts: list = field(default_factory=list)
    # Incident linkage. Payee words are case-scoped digests, never the customer's words.
    reported_amount: str | None = None
    reported_day: str | None = None
    reported_payee: list = field(default_factory=list)
    impersonation: bool = False
    pressure: bool = False
    match_clarified: bool = False
    candidate_txn: str | None = None
    candidate_payee: str | None = None
    candidate_amount: str | None = None
    candidate_at: str | None = None
    confirm_repeats: int = 0
    # Set only within one turn, after the policy engine returns A-04 and just before the proposal.
    proposal_authorised: bool = False


class StateStore:
    def __init__(self, path):
        self.path = Path(path).resolve()
        self.locks = tuple(Lock() for _ in range(64))
        with self._write() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS cases (
                id TEXT PRIMARY KEY, token_digest TEXT NOT NULL, state TEXT NOT NULL,
                pending_turn INTEGER, last_turn INTEGER NOT NULL DEFAULT 0
            )""")
            db.execute("""CREATE TABLE IF NOT EXISTS replies (
                id TEXT NOT NULL REFERENCES cases(id), turn INTEGER NOT NULL,
                reply TEXT NOT NULL, request_mac TEXT, PRIMARY KEY (id, turn)
            )""")
            if "request_mac" not in {column[1] for column in db.execute("PRAGMA table_info(replies)")}:
                db.execute("ALTER TABLE replies ADD COLUMN request_mac TEXT")
            db.execute("CREATE INDEX IF NOT EXISTS case_token_lookup ON cases(token_digest)")
            db.execute("""CREATE TABLE IF NOT EXISTS handover_delivery (
                id TEXT PRIMARY KEY REFERENCES cases(id), status TEXT NOT NULL, ticket TEXT
            )""")
            db.execute("""CREATE TABLE IF NOT EXISTS proposals (
                key TEXT PRIMARY KEY, id TEXT NOT NULL REFERENCES cases(id), status TEXT NOT NULL, reference TEXT
            )""")

    @contextmanager
    def _write(self):
        with write_slot(self.path), closing(sqlite3.connect(self.path, timeout=2)) as db, db:
            db.execute("PRAGMA foreign_keys = ON")
            db.execute("BEGIN IMMEDIATE")
            yield db

    @contextmanager
    def lock(self, case_id):
        # Kernel locks are released when a process exits. A pending turn can only
        # be recovered after this case's previous process stops holding its lock.
        slot = sha256(case_id.encode()).digest()[0] % len(self.locks)
        lock_path = f"{self.path}.turn-{slot}.lock"
        with self.locks[slot], os.fdopen(os.open(lock_path, os.O_RDWR | os.O_CREAT, 0o600), "r+b") as file:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(file.fileno(), msvcrt.LK_LOCK, 1)
            else:
                import fcntl
                fcntl.flock(file, fcntl.LOCK_EX)
            try:
                yield
            finally:
                if os.name == "nt":
                    msvcrt.locking(file.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    fcntl.flock(file, fcntl.LOCK_UN)

    def begin(self, case_id, case_token, turn, request_mac=None):
        """Claim a new turn or return its stored response. Interrupted turns stay claimed."""
        if not case_id or not case_token or type(turn) is not int or not 1 <= turn <= 2**31 - 1:
            raise CaseConflict("Invalid case identity or turn")
        digest = sha256(case_token.encode()).hexdigest()
        with self._write() as db:
            row = db.execute("SELECT token_digest, state, pending_turn, last_turn FROM cases WHERE id = ?",
                             (case_id,)).fetchone()
            if row is None:
                if db.execute("SELECT 1 FROM cases WHERE token_digest = ?", (digest,)).fetchone():
                    raise CaseAuthenticationError("Case credentials do not match")
                state = CaseState()
                db.execute("INSERT INTO cases (id, token_digest, state, pending_turn) VALUES (?, ?, ?, ?)",
                           (case_id, digest, json.dumps(asdict(state)), turn))
                return state, None
            bound, data, pending, last_turn = row
            if not compare_digest(digest, bound):
                raise CaseAuthenticationError("Case credentials do not match")
            existing = db.execute("SELECT reply, request_mac FROM replies WHERE id = ? AND turn = ?",
                                  (case_id, turn)).fetchone()
            if existing:
                if existing[1] is not None and (request_mac is None or not compare_digest(existing[1], request_mac)):
                    raise CaseConflict("Turn already has a different request")
                return None, json.loads(existing[0])
            if turn <= last_turn or pending is not None and turn < pending:
                raise CaseConflict("Turn already in progress or out of order")
            if pending is not None:
                raise InterruptedTurn(CaseState(**json.loads(data)), pending)
            db.execute("UPDATE cases SET pending_turn = ? WHERE id = ?", (turn, case_id))
            return CaseState(**json.loads(data)), None

    def finish(self, case_id, turn, state, response, request_mac=None):
        self._save(case_id, turn, state, response, request_mac, turn)

    def close_interrupted(self, case_id, turn, interrupted, response, request_mac):
        interrupted.state.closed = True
        self._save(case_id, turn, interrupted.state, response, request_mac, interrupted.pending)

    def _save(self, case_id, turn, state, response, request_mac, pending):
        with self._write() as db:
            count = db.execute("""UPDATE cases SET state = ?, pending_turn = NULL, last_turn = ?
                                  WHERE id = ? AND pending_turn = ?""",
                               (json.dumps(asdict(state)), turn, case_id, pending)).rowcount
            if count != 1:
                raise CaseConflict("Turn is not claimed")
            db.execute("INSERT INTO replies (id, turn, reply, request_mac) VALUES (?, ?, ?, ?)",
                       (case_id, turn, json.dumps(response), request_mac))

    def saved_handover(self, case_id):
        """Return the first persisted response that carried this case's handover, if any."""
        with closing(sqlite3.connect(self.path, timeout=2)) as db:
            rows = db.execute("SELECT reply FROM replies WHERE id = ? ORDER BY turn", (case_id,))
            return next((value for (text,) in rows if "handover" in (value := json.loads(text))), None)

    def set_delivery(self, case_id, status, ticket=None):
        with self._write() as db:
            db.execute("INSERT OR REPLACE INTO handover_delivery VALUES (?, ?, ?)", (case_id, status, ticket))

    def claim_proposal(self, case_id, key):
        """Record a proposal before it is sent. False means it was already claimed: do not send again."""
        with self._write() as db:
            return db.execute("INSERT OR IGNORE INTO proposals VALUES (?, ?, 'requested', NULL)",
                              (key, case_id)).rowcount == 1

    def set_proposal(self, key, status, reference=None):
        with self._write() as db:
            db.execute("UPDATE proposals SET status = ?, reference = ? WHERE key = ?", (status, reference, key))

    def proposal(self, key):
        """requested (outcome unknown), submitted, confirmed (with a reference), failed or unconfirmed."""
        with closing(sqlite3.connect(self.path, timeout=2)) as db:
            row = db.execute("SELECT status, reference FROM proposals WHERE key = ?", (key,)).fetchone()
        return row

    def delivery(self, case_id):
        """unconfirmed, confirmed (with a ticket ID) or failed. No row means nothing confirmed."""
        with closing(sqlite3.connect(self.path, timeout=2)) as db:
            row = db.execute("SELECT status, ticket FROM handover_delivery WHERE id = ?", (case_id,)).fetchone()
        return row or ("unconfirmed", None)
