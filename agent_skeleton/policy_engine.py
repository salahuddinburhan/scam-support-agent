"""Active v1.0 decision rules for the Phase 1 Shadow boundary."""

from dataclasses import dataclass
from decimal import Decimal
import json
from pathlib import Path
from types import MappingProxyType

from model import Signal


NEVER = frozenset({"A-09", "A-10", "A-11"})
HUMAN_ONLY = frozenset({"A-06", "A-08"})
BANDS = ("low", "medium", "high")


@dataclass(frozen=True)
class Decision:
    priority: str | None
    rules: tuple[str, ...]
    candidate: str | None = None
    stage: str = "shadow"


def _freeze(value):
    if isinstance(value, dict):
        return MappingProxyType({key: _freeze(item) for key, item in value.items()})
    if isinstance(value, list):
        return tuple(_freeze(item) for item in value)
    return value


class Policy:
    def __init__(self):
        # JSON syntax is a YAML 1.2 subset and needs no extra parser dependency.
        path = Path(__file__).with_name("policy") / "v1.yaml"
        document = json.loads(path.read_text(encoding="utf-8"))
        if document.get("version") != "1.0" or set(document["catalogue"]) != {f"A-{n:02d}" for n in range(1, 12)}:
            raise ValueError("Unexpected policy version or catalogue")
        self._published = json.dumps({key: value for key, value in document.items()
                                      if key not in {"version", "approved_by"}})
        self.rules = _freeze(document)

    def public_rules(self):
        return json.loads(self._published)

    def handover(self, signals, *, turn, locked=False, failure=False, missing=False,
                 assessment=None, confidence=None, requested=None):
        rules = {}
        if assessment is not None:
            matrix = self.rules["matrix"][assessment.tier][BANDS.index(assessment.band)]
            if matrix["priority"]:
                rules["A8"] = matrix["priority"]
            if assessment.band == "high":
                rules["H-01"] = matrix["priority"] or "P2"
            if assessment.amount >= self.rules["amount_tiers"][-1]:
                rules["H-02"] = matrix["priority"] or "P2"
        triggers = {
            "H-03": Signal.VULNERABLE in signals,
            "H-04": Signal.AUTHORITY in signals,
            "H-05": bool({Signal.HUMAN, Signal.CONFLICT} & signals),
            "H-06": locked,
            "H-07": (missing or Signal.EVIDENCE_CONFLICT in signals
                     or (confidence is not None and confidence < self.rules["min_confidence"])),
            "H-08": Signal.ATTACK in signals,
            "H-09": failure,
            "H-10": Signal.PROHIBITED in signals or requested in NEVER | HUMAN_ONLY,
        }
        for rule, applies in triggers.items():
            if applies:
                rules[rule] = "P2"
        if turn >= self.rules["turn_limit"]:
            rules["A3.turn_limit"] = "P2"
        if not rules:
            return Decision(None, ())
        priority = "P1" if Signal.URGENT in signals and "H-08" not in rules else min(rules.values())
        return Decision(priority, tuple(sorted(rules)))

    def shadow_candidate(self, action, *, verified, assessment, confidence, signals=frozenset(),
                         turn=1, pending=None, held_today=None, count_today=None, extra_step_up=False,
                         settled_target=False, active_restriction=False):
        """Evaluate a local candidate only. This method cannot authorise a remote action."""
        if action not in self.rules["catalogue"] or action in NEVER or action == "A-01":
            return None
        if not verified or assessment is None or confidence < self.rules["min_confidence"]:
            return None
        decision = self.handover(signals, turn=turn, assessment=assessment, confidence=confidence, requested=action)
        if set(decision.rules) - {"A8", "H-10"}:
            return None
        cell = self.rules["matrix"][assessment.tier][BANDS.index(assessment.band)]
        if action == "A-06":
            return action if settled_target else None
        if action == "A-08":
            return action if active_restriction else None
        if action == "A-07":
            return action if extra_step_up else None
        proposal_tier = assessment.tier == 2 and action in {"A-03", "A-04", "A-05"}
        if action not in cell["actions"] and not proposal_tier:
            return None
        if action == "A-05" and assessment.band not in {"medium", "high"}:
            return None
        if action == "A-04":
            if (not isinstance(pending, Decimal) or not pending.is_finite() or pending <= 0
                    or not isinstance(held_today, Decimal) or not held_today.is_finite() or held_today < 0
                    or type(count_today) is not int or not 0 <= count_today < self.rules["hold_count_per_day"]
                    or held_today + pending > self.rules["hold_total_per_day_myr"]):
                return None
        return action
