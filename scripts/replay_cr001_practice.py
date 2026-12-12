"""Read-only CR-001 feasibility counts from saved public student evidence."""

from collections import Counter
from decimal import Decimal
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "evaluation" / "phase4b4"


def count_set(path):
    counts = Counter()
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row["event"] != "case":
            continue
        counts["cases"] += 1
        counts["public_intent_label_present"] += bool(row["public_label"].get("case_type"))
        complete = any(item["outcome"] == "complete" for item in row["investigation"])
        counts["complete_masked_reads"] += complete
        for classification in row["model"]:
            confidence = classification.get("confidence")
            if classification["outcome"] == "classified" and confidence is not None:
                counts["live_confidence_observations"] += 1
                counts["confidence_in_threshold_delta"] += Decimal(".80") <= Decimal(str(confidence)) < Decimal(".85")
        counts["confirmed_handovers"] += row["delivery"] == "confirmed"
    # These journals explicitly have no authoritative incident associations, as confirmed
    # in the preserved Phase 4B.4 report. A masked-read completion is no substitute.
    return dict(counts, observed_stage="shadow", eligible_baseline=None, eligible_candidate=None,
                effect_outcomes=None, limitation="No attributable linked exposure in the retained Shadow cohort.")


if __name__ == "__main__":
    print(json.dumps({name: count_set(ROOT / f"{name}.jsonl") for name in ("practice1", "practice2")}, indent=2))
