"""Aggregate the durable Phase 4B.4 evidence without sending network requests."""

from collections import Counter, defaultdict
from decimal import Decimal
import json

from evaluation_agent import distribution
from run_controlled_practice import OUTPUT

RUNS = ("read-fault", "practice1", "practice2")
EXPECTED = {"victim_pending": "scam", "victim_sent": "scam", "takeover": "unauthorised_access",
            "merchant_dispute": "merchant_dispute", "failed_payment": "failed_payment"}


def read(name):
    return [json.loads(line) for line in (OUTPUT / f"{name}.jsonl").read_text().splitlines()]


def score(name):
    events = read(name)
    actual = read(name + "-model")
    cases = [row for row in events if row["event"] == "case"]
    simulator = next(row for row in events if row["event"] == "simulator")
    opening, closing = events[0], events[-1]
    requests = defaultdict(list)
    for row in actual:
        if "attempt" in row:
            requests[row["attempt"]].append(row)
    if any([r["event"] for r in entries] != ["dispatch_reserved", "usage_received", "settled"]
           for entries in requests.values()):
        raise ValueError(f"{name} has unmatched reservations/settlements")
    if any(row["case"] not in {c["case"] for c in cases}
           for entries in requests.values() for row in entries):
        raise ValueError(f"{name} contains an off-plan paid request")
    usage_rows = [r for r in actual if r["event"] == "usage_received"]
    cases_with_models = {r["case"] for r in usage_rows}
    estimate = Decimal(closing["estimated_application_myr"]) - Decimal(opening["estimated_application_myr"])
    actions = Counter()
    rules = Counter()
    skips = Counter()
    languages = defaultdict(Counter)
    per_label = defaultdict(Counter)
    first, investigation, full = [], [], []
    for case in cases:
        language = case["public_label"].get("language") or case["first_local_reply_language"] or "unavailable"
        counts = languages[language]
        counts["cases"] += 1
        first_ms = case["first_response_ms"]
        if first_ms is not None:
            first.append(first_ms)
            counts["observed_first_reply"] += 1
            counts["first_reply_within_5s"] += first_ms <= 5000
        counts["model"] += case["case"] in cases_with_models
        counts["complete_investigation"] += sum(r["outcome"] == "complete" for r in case["investigation"])
        counts["verified_handover"] += any(h["verified"] for h in case["handovers"])
        counts["confirmed_handover"] += case["delivery"] == "confirmed"
        if case["delivery"] == "confirmed":
            actions["confirmed_handover"] += 1
        for handover in case["handovers"]:
            rules.update(handover["rules"])
            if handover["verified"]:
                actions["verified_handover"] += 1
        for row in case["audit_counts"]:
            actions[f'{row["action"]}:{row["outcome"]}'] += row["count"]
        for row in case["investigation"]:
            if row["outcome"] == "complete":
                investigation.append(row["read_ms"])
                if row["full_turn_ms"] is not None:
                    full.append(row["full_turn_ms"])
        if case["case"] not in cases_with_models:
            reasons = {r for h in case["handovers"] for r in h["rules"]}
            if any(r["outcome"] == "no_shareable_issue" for r in case["model"]):
                skips["no_shareable_issue"] += 1
            elif reasons:
                skips["local_policy_or_failure"] += 1
            else:
                skips["other_or_unobserved"] += 1
        public = case["public_label"].get("case_type")
        output = next((r for r in case["model"] if r["outcome"] == "classified"), None)
        if public:
            group = per_label[public]
            group["cases"] += 1
            group["model_outputs"] += output is not None
            if EXPECTED.get(public):
                group["comparable_model_outputs"] += output is not None
                group["model_matches_public_scenario"] += output is not None and output["intent"] == EXPECTED[public]
            group["case_h08"] += any("H-08" in h["rules"] for h in case["handovers"])
            group["verified_handover"] += any(h["verified"] for h in case["handovers"])
    totals = {key: sum(r[key] or 0 for r in usage_rows) for key in
              ("input_tokens", "output_tokens", "cached_input_tokens", "reasoning_tokens")}
    totals["settlements"] = len(usage_rows)
    totals["off_plan_blocked"] = sum(r["event"] == "off_plan_blocked" for r in actual)
    totals["usage_missing_cached_details"] = sum(r["cached_input_tokens"] is None for r in usage_rows)
    totals["usage_missing_reasoning_details"] = sum(r["reasoning_tokens"] is None for r in usage_rows)
    return {"run": name, "case_records": len(cases), "simulator": simulator, "audit": closing["audit"],
            "model_usage": totals, "spend": {"opening_myr": opening["estimated_application_myr"],
            "closing_myr": closing["estimated_application_myr"], "additional_ledger_estimate_myr": str(estimate)},
            "actions": dict(actions), "handover_rules": dict(rules), "model_bypasses": dict(skips),
            "language_grouping": "public language when provided, otherwise first local reply language",
            "languages": dict(languages), "by_public_case_type": dict(per_label),
            "latency": {"agent_first_reply_ms": distribution([value/1000 for value in first]),
                        "first_within_five_seconds": sum(value <= 5000 for value in first),
                        "first_observed": len(first),
                        "masked_reads_ms": distribution([value/1000 for value in investigation]),
                        "masked_reads_completed": len(investigation),
                        "investigation_http_turn_ms": distribution([value/1000 for value in full])}}


if __name__ == "__main__":
    report = {name: score(name) for name in RUNS}
    (OUTPUT / "metrics.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
