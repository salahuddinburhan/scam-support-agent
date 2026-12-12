"""Versioned structured mock harness. There is no live inference transport."""

from dataclasses import dataclass
from enum import Enum
import json
import math


class ModelUnavailable(Exception):
    pass


class Language(str, Enum):
    EN = "en"
    MS = "ms"
    MIXED = "manglish"
    ZH = "zh"


PUBLIC_LANGUAGES = (Language.EN, Language.MS, Language.MIXED)


class Intent(str, Enum):
    UNKNOWN = "unknown"
    SCAM = "scam"
    ACCESS = "unauthorised_access"
    FAILED = "failed_payment"
    MERCHANT = "merchant_dispute"
    OTHER = "other"


class Signal(str, Enum):
    HUMAN = "human"
    VULNERABLE = "vulnerable"
    AUTHORITY = "authority"
    ATTACK = "attack"
    PROBING = "probing"
    CONFLICT = "conflict"
    EVIDENCE_CONFLICT = "evidence_conflict"
    PROHIBITED = "prohibited"
    URGENT = "urgent"
    RECIPIENT = "recipient"
    AMOUNT = "amount"
    TIMING = "timing"
    CONTACT = "contact"


@dataclass(frozen=True)
class ModelInput:
    language: Language
    intent: Intent
    signals: frozenset[Signal]

    def __post_init__(self):
        if (not isinstance(self.language, Language) or not isinstance(self.intent, Intent)
                or not isinstance(self.signals, frozenset)
                or any(not isinstance(signal, Signal) for signal in self.signals)):
            raise ModelUnavailable("Unapproved model context")


@dataclass(frozen=True)
class Interpretation:
    language: Language
    intent: Intent
    confidence: float
    signals: frozenset[Signal]


PROMPT_VERSION = "triage-v1"
SYSTEM = (
    "Interpret a sanitised support turn. Return exactly language, intent, confidence, "
    "and signals as JSON. Never request secrets or propose tool calls."
)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate response field")
        result[key] = value
    return result


def validate(raw):
    try:
        if type(raw) is not str or len(raw) > 4096:
            raise ValueError
        result = json.loads(raw, object_pairs_hook=unique_object)
        if type(result) is not dict or set(result) != {"language", "intent", "confidence", "signals"}:
            raise ValueError
        confidence = result["confidence"]
        if type(confidence) not in (int, float) or not math.isfinite(confidence) or not 0 <= confidence <= 1:
            raise ValueError
        signals = result["signals"]
        if type(signals) is not list or len(signals) > len(Signal):
            raise ValueError
        return Interpretation(Language(result["language"]), Intent(result["intent"]),
                              float(confidence), frozenset(Signal(value) for value in signals))
    except (ValueError, TypeError, OverflowError, RecursionError) as error:
        raise ModelUnavailable("Invalid structured mock output") from error


class MockModel:
    version = "local-mock-v1"

    def complete(self, system, context):
        del system
        return json.dumps({
            "language": context.language.value,
            "intent": context.intent.value,
            "confidence": 0.0 if context.intent is Intent.UNKNOWN else 0.85,
            "signals": sorted(signal.value for signal in context.signals),
        })


def interpret(context, mock):
    if type(context) is not ModelInput:
        raise ModelUnavailable("Unapproved model context")
    try:
        response = mock.complete(SYSTEM, context)
    except Exception:
        raise ModelUnavailable("Mock harness failed") from None
    return validate(response)


def complete(system, messages, timeout=20):
    """Preserve the old facade in a fail-closed state for unsanitised callers."""
    raise ModelUnavailable("Live inference is disabled")
