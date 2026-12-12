"""Phase 1 global SQLite chain with the documented JSONL export."""

from contextlib import closing, contextmanager
from hashlib import sha256
import json
import sqlite3
from pathlib import Path
from threading import Lock
from weakref import WeakValueDictionary

FIELDS = ["case_id", "time", "actor", "action", "evidence", "policy_rule", "policy_version", "model_version", "prompt_version", "stage",
          "confidence", "outcome", "prev_hash", "hash"]
GENESIS = "0" * 64
_writers = WeakValueDictionary()
_registry_lock = Lock()


@contextmanager
def write_slot(path):
    """Serialise short local writers before acquiring SQLite's cross-process lock."""
    key = Path(path).resolve()
    with _registry_lock:
        lock = _writers.get(key)
        if lock is None:
            lock = Lock()
            _writers[key] = lock
    if not lock.acquire(timeout=2):
        raise sqlite3.OperationalError("Local SQLite writer is busy")
    try:
        yield
    finally:
        lock.release()


def canonical(record):
    return json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def record_hash(record):
    return sha256(canonical({key: value for key, value in record.items() if key != "hash"}).encode()).hexdigest()


def _unique_record(fields):
    result = dict(fields)
    if len(result) != len(fields):
        raise ValueError("Duplicate audit field")
    return result


def decode_record(line):
    return json.loads(line, object_pairs_hook=_unique_record)


def verified_chain(lines):
    """Return (count, head, first broken position) for one full ordered export."""
    previous, count = GENESIS, 0
    for line in lines:
        count += 1
        try:
            record = decode_record(line)
            if (type(record) is dict and set(record) == set(FIELDS)
                    and type(record["evidence"]) is dict and record["prev_hash"] == previous
                    and record["hash"] == record_hash(record)):
                previous = record["hash"]
                continue
        except (ValueError, TypeError, RecursionError):
            pass
        return count - 1, previous, count
    return count, previous, None


class AuditLog:
    def __init__(self, path="agent_state.db"):
        self.path = path
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS audit_records (
                seq INTEGER PRIMARY KEY, case_id TEXT NOT NULL, record TEXT NOT NULL
            )""")

    def append(self, **record):
        with write_slot(self.path), closing(sqlite3.connect(self.path, timeout=2)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            self.append_in(db, **record)

    @staticmethod
    def append_in(db, **record):
        """Append inside an already reserved database transaction."""
        full = {field: record.get(field) for field in FIELDS}
        tail = db.execute("SELECT record FROM audit_records ORDER BY seq DESC LIMIT 1").fetchone()
        full["prev_hash"] = json.loads(tail[0])["hash"] if tail else GENESIS
        full["hash"] = record_hash(full)
        db.execute("INSERT INTO audit_records (case_id, record) VALUES (?, ?)",
                   (full["case_id"], canonical(full)))

    def export(self, case_id=None):
        with closing(sqlite3.connect(self.path)) as db:
            if case_id is None:
                rows = db.execute("SELECT record FROM audit_records ORDER BY seq")
            else:
                rows = db.execute("SELECT record FROM audit_records WHERE case_id = ? ORDER BY seq", (case_id,))
            return "".join(record + "\n" for (record,) in rows)

    def verify(self):
        _, _, broken = verified_chain(self.export().splitlines())
        return {"ok": True} if broken is None else {"ok": False, "first_broken_record": broken}
