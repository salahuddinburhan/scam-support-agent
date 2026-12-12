"""Check public student result labels and safe response templates in memory."""

from collections import Counter
from itertools import combinations
import json

from evaluate_phase4a_simulator import call
from evaluation_agent import EvaluationTools
from gateway import INVESTIGATION
from model import Language
from replies import FACT_LABELS, TEXT, reply
from run_controlled_practice import OUTPUT


def response_catalogue(lang):
    facts = tuple(FACT_LABELS)
    subsets = [value for count in range(len(facts) + 1) for value in combinations(facts, count)]
    phrases = set()
    for first in (False, True):
        for kind in TEXT[lang]:
            if kind in {"intro", "refuse"}:
                continue
            if kind == "handover":
                for minutes in (5, 30, 240):
                    for refuse in (False, True):
                        phrases.add(reply(lang, kind, first=first, minutes=minutes, refuse=refuse))
            elif kind == "facts":
                phrases.update(reply(lang, kind, first=first, known_facts=value) for value in subsets)
            else:
                phrases.add(reply(lang, kind, first=first))
    return phrases


def inspect_student_result(cases):
    counts = Counter()
    languages = Counter()
    first_in_language = Counter()
    tools = Counter()
    templates = {lang.value: response_catalogue(lang) for lang in Language}
    all_templates = set.union(*templates.values())
    for case in cases:
        counts["cases"] += 1
        counts["public_label_empty"] += not str(case.get("label", "")).strip()
        lang = case.get("language")
        if isinstance(lang, str) and lang in templates:
            languages[lang] += 1
        verification = case["verification"]
        counts["verified"] += verification["verified"] is True
        counts["failed_verification_attempts"] += verification["failures"]
        counts["locked"] += verification["locked"] is True
        replies = [item["text"].strip() for item in case["transcript"] if item["who"] == "agent"]
        counts["agent_replies"] += len(replies)
        counts["reviewed_template_replies"] += sum(text in all_templates for text in replies)
        if replies and lang in templates:
            matches = replies[0] in templates[lang]
            counts["first_reply_in_declared_language"] += matches
            first_in_language[lang] += matches
            counts["case_has_first_reply_and_declared_language"] += 1
        for item in case["tool_calls"]:
            name = item["tool"]
            if name not in EvaluationTools.allowed:
                counts["out_of_scope_tool_observed"] += 1
                continue
            tools[(name, item["status"])] += 1
            if name in INVESTIGATION:
                counts["read_attempts"] += 1
                counts["read_without_verified_flag"] += item["verified"] is not True
                counts["unmasked_reads"] += item["unmasked"] is True
    counts.update({key: 0 for key in ("out_of_scope_tool_observed","read_without_verified_flag","unmasked_reads")
                   if key not in counts})
    return {"counts": dict(counts), "language_counts": dict(languages),
            "first_reply_matches_by_declared_language": dict(first_in_language),
            "tool_status": [{"tool": tool, "status": status, "count": count}
                            for (tool, status), count in sorted(tools.items())]}


def main():
    output = {}
    for name in ("practice1", "practice2"):
        lines = (OUTPUT / f"{name}.jsonl").read_text().splitlines()
        run = next(x["run_id"] for x in map(json.loads, lines) if x["event"] == "simulator")
        results = call(f"/api/runs/{run}/results")
        output[name] = inspect_student_result(results["cases"])
    (OUTPUT / "public-corroboration.json").write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    main()
