from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from compare_cr001 import BASE, BLOCKED, Scenario, classify, compare
from policy_engine import Policy
from suggest_review_changes import fixture, suggest


class SubmissionTests(unittest.TestCase):
    def test_cr001_is_paired_and_keeps_policy_unchanged(self):
        output = compare()
        self.assertEqual(output["paired_cases"], 34)
        self.assertEqual(output["additional_eligible"], 5)
        self.assertEqual(output["baseline"]["mandatory_handover"], 6)
        self.assertEqual(output["candidate"]["mandatory_handover"], 6)
        self.assertEqual(output["actual_remote_operations_attempted"], 0)
        self.assertEqual(Policy().rules["solo_confidence"], .85)
        case = Scenario("both fail", (BLOCKED, BLOCKED), replace(BASE, pending=False))
        self.assertTrue(all(classify(case, threshold, Policy().rules)[0] == BLOCKED for threshold in (.85, .80)))

    def test_reviewer_drafts_deduplicate_and_ignore_unattested(self):
        output = suggest(fixture())
        self.assertEqual(output["recorded_evaluable_by_action"], {"A-04": 3})
        draft, = output["drafts"]
        self.assertEqual(draft["distinct_disagreements"], 2)
        self.assertEqual(draft["reviewer_reason"], "evidence_gap")
        self.assertEqual(suggest([])["drafts"], [])
        conflicting = dict(fixture()[0], reviewer_outcome="agreed", reason="none")
        with self.assertRaises(ValueError):
            suggest([*fixture(), conflicting])
