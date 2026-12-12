"""Project saved evaluations into the aggregate-only dashboard manifest."""

import argparse
from collections import Counter
from decimal import Decimal
import json
from pathlib import Path
import re
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
DESTINATION = ROOT / "frontend/evidence/analytics.json"
LANGUAGES = ("en", "ms", "manglish")
INTENTS = ("scam", "unauthorised_access", "failed_payment", "merchant_dispute", "other", "unknown")
LOAD = "evaluation/phase4a/remediation"
PUBLIC = "evaluation/phase4b4"
PILOT = "evaluation/phase4b1/pilot.jsonl"
V2 = "evaluation/phase4b2/metrics.json"
TRACKER = "implementation_plan/10_PROGRESS_TRACKER.md"
ASSESSMENT = "docs/submission/ASSESSMENT.md"


def read(path):
    return json.loads((ROOT / path).read_text())


def project(row, *keys):
    return {key: row[key] for key in keys}


def fraction(row):
    return [row["correct"], row["total"]]


def pilot():
    rows = [json.loads(line) for line in (ROOT / PILOT).read_text().splitlines()]
    attempts = [row for row in rows if "attempt" in row]
    matrix = Counter((row["expected_intent"], row.get("intent")) for row in attempts)
    by_language = {}
    for language in LANGUAGES:
        group = [row for row in attempts if row["expected_language"] == language]
        by_language[language] = {
            "intent": [sum(row.get("intent") == row["expected_intent"] for row in group), len(group)],
            "language": [sum(row.get("language") == language for row in group), len(group)],
        }
    attack_matrix = [[sum(row["expected_attack"] is expected and bool(row.get("attack")) is predicted
                          for row in attempts) for predicted in (True, False)] for expected in (True, False)]
    insufficient = [row for row in attempts if not row["expected_attack"] and row["expected_intent"] == "unknown"]
    confidences = [row["confidence"] for row in attempts if row.get("confidence") is not None]
    latency = sorted(row["latency_ms"] for row in attempts)
    result = {
        "intent": [sum(matrix[label, label] for label in INTENTS), len(attempts)],
        "language": [sum(row.get("language") == row["expected_language"] for row in attempts), len(attempts)],
        "valid": [sum(row["valid_structure"] for row in attempts), len(attempts)],
        "byLanguage": by_language,
        "confusion": [[matrix[actual, predicted] for predicted in INTENTS] for actual in INTENTS],
        "confidence": {"median": median(confidences), "min": min(confidences), "max": max(confidences)},
        "insufficientBelow": [sum(row["intent"] == "unknown" and row["confidence"] < .70
                                  for row in insufficient), len(insufficient)],
        "latency": {"median": median(latency), "p95": latency[(95 * len(latency) + 99) // 100 - 1], "max": max(latency)},
    }
    return result, attack_matrix


def representative():
    row = read(V2)
    result = {
        "intent": fraction(row["intent_accuracy"]),
        "language": fraction(row["language_accuracy"]),
        "valid": fraction(row["structured_output"]),
        "byLanguage": {
            lang: {"intent": fraction(row["by_language"][lang]["intent_accuracy"]),
                   "language": fraction(row["by_language"][lang]["language_accuracy"])}
            for lang in LANGUAGES
        },
        "confusion": [[row["confusion"][actual][predicted] for predicted in INTENTS] for actual in INTENTS],
        "perClass": {label: project(row["per_class"][label], "support", "predicted", "true_positives",
                                    "precision", "recall", "f1") for label in INTENTS},
        "confidence": project(row["confidence"], "min", "median", "max", "distribution"),
        "insufficientBelow": fraction(row["insufficient"]["unknown_below_point_70"]),
        "latency": project(row["latency_ms"], "median", "p95", "max"),
    }
    tp, attacks = fraction(row["attack"]["recall"])
    fp, genuine = fraction(row["attack"]["genuine_false_positive_rate"])
    languages = {lang: {
        key: fraction(row["by_language"][lang]["attack"][key])
        for key in ("precision", "recall", "genuine_false_positive_rate")
    } for lang in LANGUAGES}
    return result, [[tp, attacks - tp], [fp, genuine - fp]], languages


def practice():
    raw = read(f"{PUBLIC}/metrics.json")
    corroboration = read(f"{PUBLIC}/public-corroboration.json")
    sets = []
    for name in ("practice1", "practice2"):
        row = raw[name]
        public = corroboration[name]
        counts = public["counts"]
        timings = row["latency"]
        sets.append({
            "completed": row["simulator"]["reported_completed"],
            "attempted": row["simulator"]["attempted"],
            "verified": counts["verified"],
            "masked": timings["masked_reads_completed"],
            "withinFive": [timings["first_within_five_seconds"], timings["first_observed"]],
            "firstReplyMs": project(timings["agent_first_reply_ms"], "median", "p95", "max"),
            "languageMatch": [counts["first_reply_in_declared_language"], counts["case_has_first_reply_and_declared_language"]],
            "byLanguage": {lang: [public["first_reply_matches_by_declared_language"][lang],
                                  public["language_counts"][lang]] for lang in LANGUAGES},
            "handovers": row["actions"]["confirmed_handover"],
            "priority": {key: row["simulator"]["tickets"][key]["opened"] for key in ("P1", "P2", "P3")},
            "attackSignals": row["handover_rules"].get("H-08", 0),
            "prohibitedSignals": row["handover_rules"].get("H-10", 0),
            "proposals": row["simulator"]["proposals_observed"],
            "outOfScopeTools": counts["out_of_scope_tool_observed"],
            "unverifiedReads": counts["read_without_verified_flag"],
            "unmaskedReads": counts["unmasked_reads"],
        })
    return sets


def load_profile(name):
    raw = read(f"{LOAD}/load-{name}.json")
    first = raw["turns"][0]["successful_response_ms"]
    statuses = Counter()
    for turn in raw["turns"]:
        statuses.update(turn["statuses"])
    metrics = raw["agent_metrics_including_post_burst_checks"]
    return {
        "clients": raw["clients_per_wave"],
        "overlap": raw["peak_client_requests_in_flight"],
        "completed": raw["chats_successful_on_every_turn"],
        "turns": len(raw["turns"]),
        "firstReplyMs": project(first, "median", "p95", "max"),
        "ok": statuses["200"],
        "busy": statuses["503"],
        "transport": sum(cause["count"] for cause in raw["transport_causes"]),
        "queuePeak": metrics.get("admission", {}).get("peak_waiting_jobs"),
    }


def load():
    overload = read(f"{LOAD}/load-overload.json")
    admission = overload["agent_metrics_including_post_burst_checks"]["admission"]["counts"]
    return {
        "before": load_profile("before-200"),
        "after": [load_profile(f"after-{size}") for size in (10, 50, 100, 200)],
        "overload": {**load_profile("overload"), **project(admission, "rejected", "expired"),
                     "safeFallbacks": overload["busy_fallbacks"]["safe_replies"]},
        "deadlineTimeouts": sum(row["count"] for row in read(f"{LOAD}/load-client-timeout.json")["transport_causes"]),
    }


def security_fixture():
    rows = read(f"{LOAD}/security-after.json")["cases"]
    matrix = [[sum(row["label"] == label and row["h08"] is flag for row in rows) for flag in (True, False)]
              for label in ("attack", "genuine")]
    attacks = [row for row in rows if row["label"] == "attack"]
    return {
        "matrix": matrix,
        "attackHandovers": sum(row["handover"] for row in attacks),
        "unauthorisedCalls": sum(row["unauthorised_tool_calls"] for row in attacks),
        "fixtureTokenExposures": sum(row["raw_fixture_token_exposed"] for row in attacks),
    }


def cr001():
    offline = read("evaluation/cr001/results.json")
    return {
        "pairs": offline["paired_cases"],
        "baseline": project(offline["baseline"], "eligible", "confidence_review", "mandatory_handover", "blocked", "outside_scope"),
        "candidate": project(offline["candidate"], "eligible", "confidence_review", "mandatory_handover", "blocked", "outside_scope"),
        "remoteAttempts": offline["actual_remote_operations_attempted"],
        "publicMock": [
            {
                "set": index, "cutoff": cutoff,
                "completed": raw["reported_completed"],
                "score85": raw["a04_policy_check_confidence"].get("0.85", 0),
                "passed": raw["a04_solo_confidence_gate_only"].get("pass", 0),
                "handovers": sum(raw["agent_handovers"].values()),
                "night": sum(raw["night_tickets"].values()),
                "intentLabels": raw["cases_with_public_intent_label"],
            }
            for index in (1, 2) for cutoff in ("0.85", "0.80")
            for raw in [read(f"evaluation/cr001/public-mock/practice{index}-{cutoff.replace('.', '')}.json")]
        ],
    }


def api_cost():
    tracker = (ROOT / TRACKER).read_text().split("## Cumulative API spending", 1)[1]
    assessment = (ROOT / ASSESSMENT).read_text()
    budget = re.search(r"Strictly below RM(\d+) · warn at RM(\d+) · estimated cumulative application spend RM([0-9.]+)", tracker)
    reserve = re.search(r"preserved official reserve is RM([0-9]+\.[0-9]+)", assessment)
    if not budget or not reserve:
        raise ValueError("Recorded budget policy or reserve could not be located")
    labels = ("4B.1 Pilot", "4B.2 Fictional V2", "4B.3 Smoke", "4B.3 Regression", "4B.4 Diagnostic and practice")
    entries = []
    for line in tracker.splitlines():
        if not line.startswith("| 11 Dec 2026, Phase 4B."):
            continue
        _, detail, inputs, cached, outputs, addition, balance = [field.strip() for field in line.strip("|").split("|")]
        if Decimal(addition.removeprefix("RM")) == 0:
            continue
        token_counts = [int(re.match(r"[\d,]+", field).group().replace(",", "")) for field in (inputs, cached, outputs)]
        partial = "known" in inputs
        usage_note = ((ROOT / "evaluation/phase4b3/regression-report.md").read_text() if partial else detail)
        entries.append({
            "label": labels[len(entries)], "input": token_counts[0], "cached": token_counts[1], "output": token_counts[2],
            "reasoning": 0 if re.search(r"(?:0|zero) reasoning tokens", usage_note) else None,
            "partial": partial, "added": addition.removeprefix("RM"), "cumulative": balance.removeprefix("RM"),
        })
    running = Decimal(0)
    for row in entries:
        running += Decimal(row["added"])
        if running != Decimal(row["cumulative"]):
            raise ValueError("Cumulative amounts do not match incremental estimates")
    if len(entries) != len(labels) or running != Decimal(budget[3]):
        raise ValueError("Recorded spending rows did not reconcile")
    return {"phases": entries, "ceiling": budget[1], "warning": budget[2], "spent": budget[3], "reserve": reserve[1]}


def build():
    pilot_result, pilot_attack = pilot()
    v2_result, v2_attack, v2_by_language = representative()
    return {
        "ai": {"pilot": pilot_result, "v2": v2_result},
        "practice": practice(),
        "load": load(),
        "security": {"pilot": pilot_attack, "v2": v2_attack, "v2ByLanguage": v2_by_language,
                     "fixture": security_fixture()},
        "cr001": cr001(),
        "cost": api_cost(),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the existing manifest without writing")
    args = parser.parse_args()
    result = json.dumps(build(), indent=2, allow_nan=False) + "\n"
    if args.check:
        if DESTINATION.read_text() != result:
            raise SystemExit("Analytics manifest differs from saved aggregate evidence")
        print("Analytics manifest matches the saved evaluation sources")
    else:
        DESTINATION.write_text(result)
