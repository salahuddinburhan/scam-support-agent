"""Read-only investigation with explicit normalisation boundary."""

from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
import math
import re

from risk import Evidence, MissingEvidence


READS = ("get_transactions", "get_devices", "get_prior_cases", "get_open_alerts")
TRANSACTION_STATUSES = frozenset({"PENDING", "COMPLETED", "HELD", "REVERSED", "FAILED_DEBITED"})
REFERENCE = re.compile(r"[A-Za-z0-9_.:-]{1,64}")
NAME_WORD = re.compile(r"[^\W\d_]{3,}")
SCAM_CASE = re.compile(r"\b(?:scam|fraud|penipuan|tipu)\b", re.IGNORECASE)
# Customer timing words map to a calendar-day relation to the case's simulated time.
SAME_DAY, PREVIOUS_DAY = "same_day", "previous_day"


@dataclass(frozen=True)
class Snapshot:
    """Minimum useful account context. It carries no identifiers or incident attribution."""

    transaction_count: int
    device_event_count: int
    prior_case_count: int
    alert_count: int
    account_under_30_days: bool
    transaction_status_counts: tuple[tuple[str, int], ...] = ()

    def summary(self):
        return {
            "reviewed_transaction_count": self.transaction_count,
            "device_event_count": self.device_event_count,
            "prior_case_count": self.prior_case_count,
            "open_alert_count": self.alert_count,
            "account_under_30_days": self.account_under_30_days,
            "reviewed_transaction_status_counts": dict(self.transaction_status_counts),
            "incident_transaction_link": "not_verified",
            "next_step": "Corroborate the reported payment against a customer-supplied receipt or verified reference.",
        }


def _rows(payload, name):
    value = payload.get(name)
    if type(value) is not list or any(type(item) is not dict for item in value):
        raise MissingEvidence("Unrecognised list response")
    return value


def simulator_snapshot(results):
    """Validate only fields observed after lawful verification on public practice cases."""
    profile = results["get_profile"]
    opened_days = profile.get("opened_days_ago")
    transactions = _rows(results["get_transactions"], "transactions")
    if type(opened_days) is not int or opened_days < 0:
        raise MissingEvidence("Missing account age")
    for entry in transactions:
        amount = entry.get("amount")
        if (type(entry.get("status")) is not str or entry["status"] not in TRANSACTION_STATUSES
                or type(amount) not in (int, float) or not math.isfinite(amount) or amount < 0):
            raise MissingEvidence("Unrecognised transaction entry")
    return Snapshot(
        len(transactions), len(_rows(results["get_devices"], "events")),
        len(_rows(results["get_prior_cases"], "cases")), len(_rows(results["get_open_alerts"], "alerts")),
        opened_days < 30, tuple(sorted(Counter(entry["status"] for entry in transactions).items())),
    )


@dataclass(frozen=True)
class Payment:
    """One outgoing wallet payment. Every observed transaction carries a payee, so all are outgoing."""

    txn_id: str
    amount: Decimal
    status: str
    time: datetime
    payee_id: str
    payee_words: frozenset[str]


@dataclass(frozen=True)
class Account:
    """Verified masked account reads, normalised for incident matching and A2 inputs."""

    payments: tuple[Payment, ...]
    opened_days_ago: int
    device_change_at: datetime | None
    prior_scam_at: datetime | None
    alert_refs: frozenset[str]
    snapshot: Snapshot

    def payment(self, txn_id):
        return next((item for item in self.payments if item.txn_id == txn_id), None)


def _text(entry, key):
    value = entry.get(key)
    if type(value) is not str or not value:
        raise MissingEvidence(f"Missing {key}")
    return value


def _reference(entry, key):
    value = _text(entry, key)
    if not REFERENCE.fullmatch(value):
        raise MissingEvidence(f"Unrecognised {key}")
    return value


def _time(entry, key):
    value = datetime.fromisoformat(_text(entry, key))
    if value.utcoffset() is not None:
        raise MissingEvidence("Unexpected timezone in simulator time")
    return value


def simulator_account(results):
    """Validate the fields observed in verified masked practice reads (decision log, 2026-12-12).

    Any missing or unrecognised field the matcher or A2 scoring needs fails closed.
    """
    snapshot = simulator_snapshot(results)
    payments = tuple(
        Payment(_reference(entry, "txn_id"), Decimal(str(entry["amount"])), entry["status"],
                _time(entry, "time"), _reference(entry, "payee_id"),
                frozenset(word.casefold() for word in NAME_WORD.findall(_text(entry, "payee_name"))))
        for entry in _rows(results["get_transactions"], "transactions")
    )
    if len({item.txn_id for item in payments}) != len(payments):
        raise MissingEvidence("Duplicate transaction reference")
    devices = results["get_devices"]
    registered = _text(devices, "registered_device")
    events = [(_time(event, "time"), _text(event, "device_id"), _text(event, "location"))
              for event in _rows(devices, "events")]
    usual = Counter(location for _, _, location in events).most_common(1)
    changes = [moment for moment, device, location in events
               if device != registered or (usual and location != usual[0][0])]
    scams = [_time(case, "date") for case in _rows(results["get_prior_cases"], "cases")
             if SCAM_CASE.search(_text(case, "type"))]
    # Alerts carry no observed fields yet. Only the documented txn_id name is used, if present.
    alert_refs = frozenset(alert["txn_id"] for alert in _rows(results["get_open_alerts"], "alerts")
                           if type(alert.get("txn_id")) is str and REFERENCE.fullmatch(alert["txn_id"]))
    return Account(payments, results["get_profile"]["opened_days_ago"], max(changes, default=None),
                   max(scams, default=None), alert_refs, snapshot)


def _narrow(candidates, keep):
    """Apply a soft filter: use it only when it leaves at least one candidate."""
    narrowed = [item for item in candidates if keep(item)]
    return narrowed or candidates


def match_reported(account, *, amount, payee_known, day, now):
    """Pending payments consistent with what the customer reported.

    The amount, when given, is a hard filter. The payee and day narrow candidates without
    excluding them all, and so do open alerts that name a candidate. With no amount and no
    payee, nothing is matched.
    """
    candidates = [item for item in account.payments if item.status == "PENDING" and item.time <= now]
    if amount is not None:
        tolerance = max(Decimal(1), amount * Decimal("0.01"))
        candidates = [item for item in candidates if abs(item.amount - amount) <= tolerance]
    elif not any(payee_known(word) for item in candidates for word in item.payee_words):
        return []
    candidates = _narrow(candidates, lambda item: any(payee_known(word) for word in item.payee_words))
    if day == SAME_DAY:
        candidates = _narrow(candidates, lambda item: item.time.date() == now.date()
                             or now - item.time <= timedelta(hours=24))
    elif day == PREVIOUS_DAY:
        candidates = _narrow(candidates, lambda item: item.time.date() == now.date() - timedelta(days=1))
    return _narrow(candidates, lambda item: item.txn_id in account.alert_refs)


def investigate(gateway, normalise):
    if normalise is None:
        raise MissingEvidence("Investigation response contract has not been verified")
    reads = ("get_profile", *READS) if normalise in (simulator_snapshot, simulator_account) else READS
    results = {name: gateway.call(name) for name in reads}
    try:
        evidence = normalise(results)
    except (TypeError, ValueError, KeyError, AttributeError, OverflowError, ArithmeticError):
        raise MissingEvidence("Unrecognised investigation result") from None
    if not isinstance(evidence, (Evidence, Snapshot, Account)):
        raise MissingEvidence("Unrecognised investigation result")
    return evidence
