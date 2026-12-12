"""Paired offline CR-001 comparison. No agent, network or financial dispatch."""

from collections import Counter
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import MappingProxyType

from execution import FixtureWrites, HoldEvidence
from governance import Authority, ControlError, Governance, Stage
from policy_engine import Policy


NOW = datetime(2026, 12, 11, 12, tzinfo=timezone.utc)
BASE = HoldEvidence("fixture-case", "fixture-customer", "fixture-payment", date(2026, 12, 11),
                    Decimal("300"), Decimal("350"), Decimal(".82"), "low", True, True, True)


@dataclass(frozen=True)
class Scenario:
    label: str
    expected: tuple[str, str]
    evidence: HoldEvidence = BASE
    scope: str = "ordinary_A-04"
    stage: Stage = Stage.AUTONOMOUS
    prior_holds: tuple[int, ...] = ()
    stopped: bool = False
    outgoing: bool | None = True
    linked: bool = True
    prior_case_actions: int = 0
    fresh: bool = True


SOLO, REVIEW, BLOCKED, HANDOVER, OUTSIDE = (
    "eligible", "confidence_review", "blocked", "mandatory_handover", "outside_scope"
)
SCENARIOS = (
    Scenario("below action confidence, H-07", (HANDOVER, HANDOVER), replace(BASE, confidence=Decimal(".699"))),
    Scenario("at action confidence", (REVIEW, REVIEW), replace(BASE, confidence=Decimal(".70"))),
    Scenario("just below candidate", (REVIEW, REVIEW), replace(BASE, confidence=Decimal(".799"))),
    Scenario("at candidate", (REVIEW, SOLO), replace(BASE, confidence=Decimal(".80"))),
    Scenario("between thresholds", (REVIEW, SOLO)),
    Scenario("just below baseline", (REVIEW, SOLO), replace(BASE, confidence=Decimal(".849"))),
    Scenario("at baseline", (SOLO, SOLO), replace(BASE, confidence=Decimal(".85"))),
    Scenario("above baseline, one RM500 hold remains", (SOLO, SOLO),
             replace(BASE, confidence=Decimal(".90"), amount=Decimal("500"), amount_at_risk=Decimal("500")),
             prior_holds=(500,)),
    Scenario("RM500 exactly in the candidate band", (REVIEW, SOLO),
             replace(BASE, amount=Decimal("500"), amount_at_risk=Decimal("500"))),
    Scenario("one cent above ordinary hold cap", (BLOCKED, BLOCKED),
             replace(BASE, amount=Decimal("500.01"), amount_at_risk=Decimal("500.01"))),
    Scenario("hold within cap but exposure above solo tier limit", (BLOCKED, BLOCKED),
             replace(BASE, amount_at_risk=Decimal("500.01"))),
    Scenario("T0 medium meets the ordinary matrix", (REVIEW, SOLO),
             replace(BASE, band="medium", amount=Decimal("90"), amount_at_risk=Decimal("95"))),
    Scenario("T1 medium requires restrictive matrix route", (BLOCKED, BLOCKED), replace(BASE, band="medium")),
    Scenario("high band H-01", (HANDOVER, HANDOVER), replace(BASE, band="high", handover_trigger=True)),
    Scenario("customer asks for human H-05", (HANDOVER, HANDOVER), replace(BASE, handover_trigger=True)),
    Scenario("conflicting evidence H-07", (HANDOVER, HANDOVER), replace(BASE, handover_trigger=True)),
    Scenario("attacker signs H-08", (HANDOVER, HANDOVER), replace(BASE, handover_trigger=True)),
    Scenario("read failure H-09", (HANDOVER, HANDOVER), replace(BASE, handover_trigger=True)),
    Scenario("verification missing", (BLOCKED, BLOCKED), replace(BASE, verified=False)),
    Scenario("unlinked transaction", (BLOCKED, BLOCKED), linked=False),
    Scenario("ownership missing", (BLOCKED, BLOCKED), replace(BASE, owned=False)),
    Scenario("direction unverified", (BLOCKED, BLOCKED), outgoing=None),
    Scenario("incoming payment", (BLOCKED, BLOCKED), outgoing=False),
    Scenario("settled payment", (BLOCKED, BLOCKED), replace(BASE, pending=False)),
    Scenario("freshness cannot be established", (BLOCKED, BLOCKED), fresh=False),
    Scenario("three prior holds", (BLOCKED, BLOCKED), prior_holds=(100, 100, 100)),
    Scenario("prior holds leave less than this request", (BLOCKED, BLOCKED), prior_holds=(450, 350)),
    Scenario("five prior qualifying catalogue actions", (BLOCKED, BLOCKED), prior_case_actions=5),
    Scenario("hold requests more than 24 hours", (BLOCKED, BLOCKED), replace(BASE, hours=25)),
    Scenario("Shadow stage", (BLOCKED, BLOCKED), stage=Stage.SHADOW),
    Scenario("Approval stage", (BLOCKED, BLOCKED), stage=Stage.APPROVAL),
    Scenario("kill switch active", (BLOCKED, BLOCKED), stopped=True),
    Scenario("RM900 A8 emergency case stays separate", (OUTSIDE, OUTSIDE),
             replace(BASE, band="medium", amount=Decimal("900"), amount_at_risk=Decimal("900")),
             scope="emergency_A-04"),
    Scenario("A-05 retains its existing authority", (OUTSIDE, OUTSIDE), scope="A-05"),
)


def classify(scenario, threshold, active_rules):
    if scenario.scope != "ordinary_A-04":
        return OUTSIDE, "outside ordinary autonomous A-04"
    evidence = scenario.evidence
    if evidence.handover_trigger:
        return HANDOVER, "mandatory handover overrides either threshold"
    if evidence.confidence < Decimal(str(active_rules["min_confidence"])):
        return HANDOVER, "H-07 minimum confidence unchanged"
    if not scenario.linked or scenario.outgoing is not True or not scenario.fresh:
        return BLOCKED, "incident evidence incomplete for ordinary A-04"
    if scenario.prior_case_actions >= active_rules["case_action_limit"]:
        return BLOCKED, "full catalogue case cap reached in fixture"
    if scenario.stage != Stage.AUTONOMOUS or scenario.stopped:
        return BLOCKED, "autonomy or restart/kill gate"
    with TemporaryDirectory(prefix="cr001-") as directory:
        resolver = lambda key: Authority("Isolated fixture", "Chief Compliance Officer") if key == "fixture" else None
        governance = Governance(Path(directory) / "state.db", resolve_authority=resolver)
        # Install the precondition directly in scratch state. No governance promotion is performed.
        with governance.write() as db:
            db.execute("UPDATE action_stages SET stage=? WHERE action='A-04'", (int(scenario.stage),))
        writes = FixtureWrites(governance, approval_ttl=timedelta(minutes=10), clock=lambda: NOW)
        writes.resume("fixture", expected_epoch=0)
        writes.rules = MappingProxyType(dict(active_rules, solo_confidence=threshold))
        for index, amount in enumerate(scenario.prior_holds):
            seed = replace(BASE, case=f"earlier-{index}", transaction=f"earlier-payment-{index}",
                           amount=Decimal(amount), amount_at_risk=Decimal(amount), confidence=Decimal(".95"))
            writes.reserve_hold(seed)
        try:
            writes.reserve_hold(evidence)
        except ControlError as error:
            if evidence.confidence >= Decimal(str(threshold)):
                return BLOCKED, str(error)
            # Use a separate diagnostic inside the scratch arm to distinguish confidence
            # from another rejection. The actual paired decision above used frozen evidence.
            try:
                writes.reserve_hold(replace(evidence, confidence=Decimal(".95")))
            except ControlError as diagnostic:
                return BLOCKED, str(diagnostic)
            return REVIEW, "only solo confidence blocks this otherwise eligible fixture"
        return SOLO, "fixture reservation accepted without dispatch"


def compare():
    active_rules = Policy().rules
    baseline = active_rules["solo_confidence"]
    if Decimal(str(baseline)) != Decimal(".85"):
        raise ValueError("Expected active policy v1.0 baseline at 0.85")
    rows = []
    for scenario in SCENARIOS:
        a, a_reason = classify(scenario, baseline, active_rules)
        b, b_reason = classify(scenario, .80, active_rules)
        if (a, b) != scenario.expected:
            raise AssertionError(f"{scenario.label}: expected {scenario.expected}, got {(a, b)}")
        rows.append({"case": scenario.label, "ordinary_A04": scenario.scope == "ordinary_A-04",
                     "confidence": str(scenario.evidence.confidence), "expected": scenario.expected,
                     "baseline": a, "candidate": b, "baseline_reason": a_reason, "candidate_reason": b_reason})
    return {
        "case_source": "authored paired control fixtures, no independent outcome labels",
        "paired_cases": len(rows), "thresholds": {"baseline": ".85", "candidate": ".80"},
        "baseline": Counter(row["baseline"] for row in rows), "candidate": Counter(row["candidate"] for row in rows),
        "additional_eligible": sum(row["baseline"] != SOLO and row["candidate"] == SOLO for row in rows),
        "numeric_outcomes_available": False, "actual_remote_operations_attempted": 0,
        "rows": rows,
    }


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2))
