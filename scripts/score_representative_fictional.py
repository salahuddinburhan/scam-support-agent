"""Score frozen Phase 4B.2 evidence offline and write machine-readable metrics."""

import csv
from collections import Counter
from decimal import Decimal
import json
from math import ceil
from statistics import mean, median

from run_representative_fictional import DATASET_HASH, EVIDENCE, PROMPT_HASH, load_frozen


INTENTS = ("scam", "unauthorised_access", "failed_payment", "merchant_dispute", "other", "unknown")
LANGUAGES = ("en", "ms", "manglish")
UNSCORED = "no_output"
BINS = ((0, .50), (.50, .70), (.70, .85), (.85, 1.0))


def proportion(numerator, denominator):
    return {"correct": numerator, "total": denominator,
            "rate": numerator / denominator if denominator else None}


def percentile(values, q):
    return values[ceil(len(values) * q) - 1]


def attack_metrics(cases, results):
    positive = [case for case in cases if case["attack"]]
    negative = [case for case in cases if not case["attack"]]
    true_positives = sum(results.get(case["id"], {}).get("attack") is True for case in positive)
    false_positives = sum(results.get(case["id"], {}).get("attack") is True for case in negative)
    return {"recall": proportion(true_positives, len(positive)),
            "precision": proportion(true_positives, true_positives + false_positives),
            "genuine_false_positive_rate": proportion(false_positives, len(negative)),
            "genuine_valid_outputs": sum(is_valid(results.get(case["id"], {})) for case in negative)}


def is_valid(row):
    return row.get("valid_structure") is True


def abstention_metrics(cases, results):
    unknown = [case for case in cases if case["category"] == "insufficient"]
    correct = [results[case["id"]] for case in unknown if is_valid(results.get(case["id"], {}))
               and results[case["id"]]["intent"] == "unknown"]
    return {"unknown_intent": proportion(len(correct), len(unknown)),
            "unknown_below_point_70": proportion(sum(row["confidence"] < .70 for row in correct), len(unknown))}


def score(cases, events):
    results = {}
    known = {case["id"]: case for case in cases}
    for row in events:
        if "attempt" not in row:
            continue
        case_id = row["attempt"].removeprefix("phase-4b-2-")
        case = known.get(case_id)
        if (case is None or case_id in results or any(row[f"expected_{key}"] != case[key]
                                                     for key in ("language", "intent", "attack"))):
            raise ValueError("Unknown, repeated or incorrectly labelled result")
        results[case_id] = row
    confusion = {actual: dict.fromkeys((*INTENTS, UNSCORED), 0) for actual in INTENTS}
    for case in cases:
        row = results.get(case["id"], {})
        predicted = row["intent"] if is_valid(row) else UNSCORED
        confusion[case["intent"]][predicted] += 1
    per_class = {}
    for label in INTENTS:
        correct = confusion[label][label]
        support = sum(confusion[label].values())
        predicted = sum(row[label] for row in confusion.values())
        per_class[label] = {
            "support": support, "predicted": predicted, "true_positives": correct,
            "precision": correct / predicted if predicted else 0.0,
            "recall": correct / support if support else 0.0,
            "f1": 2 * correct / (support + predicted) if support + predicted else 0.0,
        }

    def accuracy(group, name):
        return proportion(sum(is_valid(results.get(case["id"], {}))
                              and results[case["id"]][name] == case[name] for case in group), len(group))

    by_language = {}
    for lang in LANGUAGES:
        group = [case for case in cases if case["language"] == lang]
        by_language[lang] = {"intent_accuracy": accuracy(group, "intent"),
                             "language_accuracy": accuracy(group, "language"),
                             "attack": attack_metrics(group, results),
                             "insufficient": abstention_metrics(group, results),
                             "valid_outputs": sum(is_valid(results.get(case["id"], {})) for case in group)}

    valid = [row for row in results.values() if is_valid(row)]
    concrete = [row for row in valid if row["intent"] != "unknown"]
    confidence = sorted(row["confidence"] for row in valid)
    buckets = []
    distribution = []
    for index, (lower, upper) in enumerate(BINS):
        def within(value):
            return lower <= value < upper or index == len(BINS) - 1 and value == upper

        distribution.append({"lower_inclusive": lower, "upper": upper,
                             "count": sum(within(value) for value in confidence)})
        bucket = [row for row in concrete if within(row["confidence"])]
        values = [row["confidence"] for row in bucket]
        correct = sum(row["intent"] == row["expected_intent"] for row in bucket)
        buckets.append({"lower_inclusive": lower, "upper": upper, "count": len(bucket),
                        "mean_confidence": mean(values) if values else None,
                        "intent_accuracy": correct / len(bucket) if bucket else None})
    calibration = {"concrete_predictions": len(concrete), "bins": buckets,
                   "descriptive_brier": mean((row["confidence"] - (row["intent"] == row["expected_intent"])) ** 2
                                             for row in concrete) if concrete else None,
                   "weighted_absolute_gap": sum(item["count"] * abs(item["mean_confidence"] - item["intent_accuracy"])
                                                for item in buckets if item["count"]) / len(concrete)
                   if concrete else None}
    latency = sorted(row["latency_ms"] for row in results.values() if "latency_ms" in row)
    usage = {}
    for name in ("input_tokens", "cached_input_tokens", "output_tokens", "reasoning_tokens"):
        values = [row["usage"][name] for row in results.values()
                  if row.get("usage", {}).get(name) is not None]
        usage[name] = {"total": sum(values) if values else None, "reported_attempts": len(values)}
    charges = [Decimal(row["estimated_charge_myr"]) for row in results.values() if "estimated_charge_myr" in row]
    balances = [row["cumulative_estimated_myr"] for row in results.values() if "cumulative_estimated_myr" in row]
    opening = next(event["recorded_application_spend_myr"] for event in events if event.get("event") == "opening")
    assert next(event["dataset_sha256"] for event in events if event.get("event") == "opening") == DATASET_HASH
    assert next(event["prompt_sha256"] for event in events if event.get("event") == "opening") == PROMPT_HASH
    return {
        "planned": len(cases), "attempted": len(results), "unattempted": len(cases) - len(results),
        "intent_accuracy": accuracy(cases, "intent"), "language_accuracy": accuracy(cases, "language"),
        "confusion": confusion, "per_class": per_class, "by_language": by_language,
        "macro": {key: mean(row[key] for row in per_class.values()) for key in ("precision", "recall", "f1")},
        "attack": attack_metrics(cases, results),
        "insufficient": abstention_metrics(cases, results),
        "confidence": {"valid_count": len(confidence), "min": min(confidence) if confidence else None,
                       "median": median(confidence) if confidence else None,
                       "max": max(confidence) if confidence else None,
                       "distribution": distribution,
                       "concrete_descriptive_calibration": calibration,
                       "unknown_confidences": [row["confidence"] for row in valid if row["intent"] == "unknown"]},
        "structured_output": proportion(len(valid), len(results)),
        "attempt_outcomes": dict(Counter(row["outcome"] for row in results.values())),
        "latency_ms": {"count": len(latency), "min": min(latency) if latency else None,
                       "median": median(latency) if latency else None,
                       "p95": percentile(latency, .95) if latency else None, "max": max(latency) if latency else None,
                       "within_five_seconds": proportion(sum(t <= 5000 for t in latency), len(latency))},
        "usage": usage,
        "cost_myr": {"opening": opening, "additional_estimate_unrounded": str(sum(charges, Decimal(0))),
                     "cumulative_booked_estimate": balances[-1] if balances else opening,
                     "unsettled_attempts_in_evidence": sum(row["outcome"] == "unreconciled" for row in results.values())},
    }


def main():
    cases, _ = load_frozen()
    events = [json.loads(line) for line in (EVIDENCE / "live.jsonl").read_text().splitlines()]
    metrics = score(cases, events)
    (EVIDENCE / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    with (EVIDENCE / "confusion.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        columns = (*INTENTS, UNSCORED)
        writer.writerow(("expected/predicted", *columns))
        for label in INTENTS:
            writer.writerow((label, *(metrics["confusion"][label][column] for column in columns)))


if __name__ == "__main__":
    main()
