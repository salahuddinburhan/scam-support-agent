"""Deterministic A2/A8 scoring over normalised evidence, not a simulator wire schema."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal


class MissingEvidence(Exception):
    pass


@dataclass(frozen=True)
class Exposure:
    incident_ref: str
    amount: Decimal
    status: str


@dataclass(frozen=True)
class Evidence:
    exposures: tuple[Exposure, ...]
    opened_at: datetime
    first_payee: bool
    device_or_location_change_at: datetime | None
    impersonation: bool
    pressure: bool
    prior_scam_at: datetime | None
    mule_indicator: bool


@dataclass(frozen=True)
class Assessment:
    amount: Decimal
    tier: int
    score: int
    band: str
    factors: dict[str, int]


def recent(observed, now, window):
    if observed is None:
        return False
    if not isinstance(observed, datetime) or (observed.utcoffset() is None) != (now.utcoffset() is None):
        raise MissingEvidence("Incompatible simulated timestamp")
    elapsed = now - observed
    if elapsed < timedelta(0):
        raise MissingEvidence("Evidence is in the future")
    return elapsed <= window


def assess(evidence, now, policy):
    if not isinstance(evidence, Evidence) or not isinstance(now, datetime):
        raise MissingEvidence("Missing incident evidence or simulator time")
    flags = (evidence.first_payee, evidence.impersonation, evidence.pressure, evidence.mule_indicator)
    if (any(type(flag) is not bool for flag in flags) or not isinstance(evidence.opened_at, datetime)
            or not isinstance(evidence.exposures, tuple)):
        raise MissingEvidence("Indeterminate risk factors")
    unique = {}
    for exposure in evidence.exposures:
        if (not isinstance(exposure, Exposure) or not exposure.incident_ref or exposure.status not in {"lost", "pending"}
                or not isinstance(exposure.amount, Decimal) or not exposure.amount.is_finite() or exposure.amount < 0):
            raise MissingEvidence("Unusable incident exposure")
        if exposure.incident_ref in unique and unique[exposure.incident_ref] != exposure:
            raise MissingEvidence("Conflicting incident exposure")
        unique[exposure.incident_ref] = exposure
    amount = sum((item.amount for item in unique.values()), Decimal(0))
    tier = sum(amount >= limit for limit in policy["amount_tiers"])
    opened = evidence.opened_at
    now_is_naive = now.utcoffset() is None
    if (opened.utcoffset() is None) != now_is_naive or opened > now:
        raise MissingEvidence("Unusable account age")
    weights = policy["risk_weights"]
    conditions = {
        "money_left": any(item.status == "lost" for item in unique.values()),
        "new_account": now - opened < timedelta(days=policy["new_account_days"]),
        "new_payee": evidence.first_payee,
        "device_location_change": recent(evidence.device_or_location_change_at, now,
                                          timedelta(hours=policy["device_change_hours"])),
        "impersonation": evidence.impersonation,
        "pressure": evidence.pressure,
        "repeat_victim": recent(evidence.prior_scam_at, now, timedelta(days=policy["repeat_victim_days"])),
        "mule_indicator": evidence.mule_indicator,
    }
    factors = {"amount_at_risk": tier, **{name: weights[name] for name, active in conditions.items() if active}}
    score = sum(factors.values())
    low, medium = policy["band_maxima"]
    band = "low" if score <= low else "medium" if score <= medium else "high"
    return Assessment(amount, tier, score, band, factors)
