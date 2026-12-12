"""SQLite reservations for the approved cumulative MYR budget. No model transport."""

from contextlib import closing, contextmanager
from decimal import Decimal, ROUND_CEILING
from hashlib import sha256
from hmac import compare_digest
import json
from pathlib import Path
import sqlite3
from threading import Lock


class BudgetExceeded(Exception):
    pass


class BudgetUnreconciled(BudgetExceeded):
    pass


CAP = Decimal("5")
WARNING = Decimal("4")
UNIT = Decimal("0.000001")


def units(amount):
    value = Decimal(str(amount))
    if not value.is_finite() or value < 0:
        raise ValueError("Expected a finite, nonnegative MYR cost")
    return int((value / UNIT).to_integral_value(rounding=ROUND_CEILING))


def estimate_myr(uncached, cached, output, *, rates, fx, extra_usd=0):
    """Rates are verified USD per million tokens, supplied by the caller."""
    counts = (uncached, cached, output)
    if any(type(count) is not int or count < 0 for count in counts) or len(rates) != len(counts):
        raise ValueError("Invalid token counts or rates")
    prices = tuple(Decimal(str(rate)) for rate in rates)
    exchange = Decimal(str(fx))
    extras = Decimal(str(extra_usd))
    if (any(not rate.is_finite() or rate < 0 for rate in (*prices, extras))
            or not exchange.is_finite() or exchange <= 0):
        raise ValueError("Invalid price or exchange rate")
    return (sum(count * rate for count, rate in zip(counts, prices)) / 1_000_000 + extras) * exchange


class Budget:
    def __init__(self, path, *, expected_receipt=None):
        # A fresh mock process, a recovered database and a different agent must
        # all provide the latest receipt from the independently held record.
        self.path = Path(path).resolve()
        self.receipt = expected_receipt
        self.lock = Lock()

    @classmethod
    def create_reconciled(cls, path, *, opening_myr):
        """Explicit one-time provisioning after verifying the cumulative opening balance."""
        budget = cls(path)
        opening = units(opening_myr)
        with closing(sqlite3.connect(budget.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            # No IF NOT EXISTS: existing or legacy ledgers require reconciliation.
            db.execute("""CREATE TABLE api_budget (
                id TEXT PRIMARY KEY, reserved INTEGER NOT NULL, settled INTEGER
            )""")
            db.execute("CREATE TABLE api_budget_guard (singleton INTEGER PRIMARY KEY, opening INTEGER NOT NULL)")
            db.execute("INSERT INTO api_budget_guard VALUES (1,?)", (opening,))
            _, _, budget.receipt = budget._read(db)
        return budget

    @staticmethod
    def _read(db):
        guards = db.execute("SELECT singleton,opening FROM api_budget_guard").fetchall()
        if len(guards) != 1 or guards[0][0] != 1 or type(guards[0][1]) is not int or guards[0][1] < 0:
            raise BudgetUnreconciled("Budget opening balance is missing or invalid")
        opening = guards[0][1]
        settled = projected = opening
        rows = db.execute("SELECT id,reserved,settled FROM api_budget ORDER BY id").fetchall()
        for request, reserved, actual in rows:
            if (type(request) is not str or not request or type(reserved) is not int or reserved <= 0
                    or actual is not None and (type(actual) is not int or actual < 0)):
                raise BudgetUnreconciled("Budget reservation record is invalid")
            settled += actual or 0
            projected += reserved if actual is None else actual
        receipt = sha256(json.dumps([opening, rows], separators=(",", ":")).encode()).hexdigest()
        return projected, settled, receipt

    @contextmanager
    def _write(self):
        with self.lock:
            if type(self.receipt) is not str or len(self.receipt) != 64 or not self.receipt.isascii():
                raise BudgetUnreconciled("Latest independent budget receipt is required")
            try:
                with closing(sqlite3.connect(self.path.as_uri() + "?mode=rw", uri=True)) as db, db:
                    db.execute("BEGIN IMMEDIATE")
                    projected, _, observed = self._read(db)
                    if not compare_digest(self.receipt, observed):
                        raise BudgetUnreconciled("Budget ledger must be reconciled with the current receipt")
                    yield db, projected
                    _, _, receipt = self._read(db)
            except sqlite3.DatabaseError as error:
                raise BudgetUnreconciled("Budget ledger is unavailable or inconsistent") from error
            self.receipt = receipt

    def reserve(self, request_id, maximum, buffer, assessed_run_reserve=0, *, scope=None):
        cost, margin = units(maximum), units(buffer)
        reserved = cost + margin
        if cost == 0 or margin == 0:
            raise ValueError("Paid reservation needs a positive bound and buffer")
        with self._write() as (db, total):
            if total + reserved + units(assessed_run_reserve) >= units(CAP):
                raise BudgetExceeded("Projected spend must remain below RM5")
            if scope is not None:
                prefix, attempts, limit = scope
                if not prefix or not request_id.startswith(prefix):
                    raise ValueError("Request is outside the approved spend scope")
                count, scoped_total = db.execute(
                    """SELECT COUNT(*), COALESCE(SUM(COALESCE(settled,reserved)),0)
                       FROM api_budget WHERE substr(id,1,?)=?""", (len(prefix), prefix)
                ).fetchone()
                if count >= attempts or scoped_total + reserved > units(limit):
                    raise BudgetExceeded("The approved smoke run envelope is exhausted")
            db.execute("INSERT INTO api_budget VALUES (?, ?, NULL)", (request_id, reserved))

    def reconciled_balance(self):
        """Validate the external receipt and require final usage for all prior requests."""
        with self._write() as (db, projected):
            if db.execute("SELECT 1 FROM api_budget WHERE settled IS NULL LIMIT 1").fetchone() is not None:
                raise BudgetUnreconciled("Outstanding API requests require reconciliation")
            return projected * UNIT

    def settle(self, request_id, actual):
        with self._write() as (db, _):
            row = db.execute("SELECT settled FROM api_budget WHERE id = ?", (request_id,)).fetchone()
            charged = units(actual)
            if row is None or (row[0] is not None and row[0] != charged):
                raise ValueError("Invalid reservation settlement")
            db.execute("UPDATE api_budget SET settled = ? WHERE id = ?", (charged, request_id))
            _, total, _ = self._read(db)
            return total * UNIT, total >= units(WARNING)
