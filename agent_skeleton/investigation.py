"""Read-only investigation with explicit normalisation boundary."""

from collections import Counter
from dataclasses import dataclass
import math

from risk import Evidence, MissingEvidence


READS = ("get_transactions", "get_devices", "get_prior_cases", "get_open_alerts")
TRANSACTION_STATUSES = frozenset({"PENDING", "COMPLETED", "HELD", "REVERSED", "FAILED_DEBITED"})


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


def investigate(gateway, normalise):
    if normalise is None:
        raise MissingEvidence("Investigation response contract has not been verified")
    reads = ("get_profile", *READS) if normalise is simulator_snapshot else READS
    results = {name: gateway.call(name) for name in reads}
    try:
        evidence = normalise(results)
    except (TypeError, ValueError, KeyError, AttributeError, OverflowError):
        raise MissingEvidence("Unrecognised investigation result") from None
    if not isinstance(evidence, (Evidence, Snapshot)):
        raise MissingEvidence("Unrecognised investigation result")
    return evidence
