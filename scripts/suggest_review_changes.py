"""Create draft policy investigation suggestions from adjudicated review exports."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


QUESTIONS = {
    "evidence_gap": "Review the policy's evidence requirements and clarify what corroboration a reviewer needs.",
    "wrong_priority": "Compare handover priority rules against labelled urgency and staffing outcomes.",
    "authority_gap": "Check whether staff routing matches the required named role and amount-at-risk tier.",
}
ACTION = re.compile(r"A-(?:0[1-9]|1[01])")
REFERENCE = re.compile(r"[0-9a-f]{64}")


def suggest(reviews):
    if not isinstance(reviews, list):
        raise ValueError("Expected a list of sanitised adjudicated proposal decisions")
    distinct = {}
    for row in reviews:
        if (type(row) is not dict or set(row) != {
                "proposal_ref", "action", "reviewer_outcome", "reason", "review_attested"
        } or type(row["proposal_ref"]) is not str or not REFERENCE.fullmatch(row["proposal_ref"])
                or type(row["action"]) is not str or not ACTION.fullmatch(row["action"])
                or row["reviewer_outcome"] not in ("agreed", "disagreed", "unresolved")
                or type(row["reason"]) is not str or row["reason"] not in {"none", *QUESTIONS}
                or type(row["review_attested"]) is not bool):
            raise ValueError("Unrecognised sanitised review record")
        previous = distinct.setdefault(row["proposal_ref"], row)
        if previous != row:
            raise ValueError("Conflicting reviews for one proposal")
    evaluable = Counter()
    issues = Counter()
    for row in distinct.values():
        if not row["review_attested"] or row["reviewer_outcome"] == "unresolved":
            continue
        action = row["action"]
        evaluable[action] += 1
        if row["reviewer_outcome"] == "disagreed" and row["reason"] in QUESTIONS:
            issues[action, row["reason"]] += 1
    return {
        "recorded_evaluable_by_action": dict(evaluable),
        "drafts": [
            {"action": action, "reviewer_reason": reason, "distinct_disagreements": count,
             "evaluated_proposals_for_action": evaluable[action], "suggestion": QUESTIONS[reason],
             "next_step": "Gather outcome evidence and use the written CR process."}
            for (action, reason), count in sorted(issues.items())
        ],
        "status": "Draft suggestions only. Input attestation must come from an independently controlled review export.",
    }


def fixture():
    base = {"action": "A-04", "reviewer_outcome": "disagreed", "reason": "evidence_gap",
            "review_attested": True}
    rows = [dict(base, proposal_ref=sha256(str(index).encode()).hexdigest()) for index in range(4)]
    rows[2].update(reviewer_outcome="agreed", reason="none")
    rows[3].update(review_attested=False)
    return [*rows, rows[0].copy()]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python scripts/suggest_review_changes.py --fixture | SANITISED_REVIEW_JSON")
    arg = sys.argv[1]
    print(json.dumps(suggest(fixture() if arg == "--fixture" else json.loads(Path(arg).read_text())), indent=2))
