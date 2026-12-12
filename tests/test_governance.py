from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from governance import Authority, ControlError, Governance, Review, Stage


def authority(credential):
    return {
        "reviewer": Authority("Fixture Reviewer", "Fraud Analyst"),
        "support": Authority("Fixture Support", "Level 1 Support"),
        "compliance": Authority("Fixture Compliance Officer", "Chief Compliance Officer"),
        "senior": Authority("Fixture Senior", "Level 2 Senior Support"),
        "manager": Authority("Fixture Manager", "Manager"),
        "fraud_head": Authority("Fixture Fraud Head", "Head of Fraud Risk"),
        "ops_head": Authority("Fixture Operations Head", "Head of Customer Operations"),
    }.get(credential)


def reviews(gov, action="A-04", prefix="shadow", count=200, *, revision=0, mismatches=0):
    for number in range(count):
        gov.record_review(action, Review(f"{prefix}-{number}", True, number >= mismatches, tier=0),
                          "reviewer", expected_revision=revision)


class GovernanceTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name, "state.db")
        self.gov = Governance(self.path, resolve_authority=authority)

    def test_199_insufficient_and_190_of_200_requires_named_approval(self):
        reviews(self.gov, count=199, mismatches=10)
        for credential in ("reviewer", "compliance"):
            with self.assertRaises(ControlError):
                self.gov.promote("A-04", credential, expected_revision=0)
        self.gov.record_review("A-04", Review("case-200", True, True, tier=0), "reviewer", expected_revision=0)
        with self.assertRaises(ControlError):
            self.gov.promote("A-04", "reviewer", expected_revision=0)
        with self.assertRaises(ControlError):
            self.gov.promote("A-04", "compliance", expected_revision=1)
        self.assertEqual(self.gov.stages()["A-04"]["agreement"], .95)
        self.gov.promote("A-04", "compliance", expected_revision=0)
        reopened = Governance(self.path, resolve_authority=authority)
        self.assertEqual(reopened.stages()["A-04"]["stage"], "approval")
        with self.assertRaises(ControlError):
            reopened.promote("A-04", "compliance", expected_revision=1)

    def test_critical_disagreement_and_below_95_percent_block_promotion(self):
        reviews(self.gov, "A-03", mismatches=11)
        reviews(self.gov, "A-04", count=199)
        self.gov.record_review("A-04", Review("critical", True, False, unsafe=True, tier=0),
                               "reviewer", expected_revision=0)
        for action in ("A-03", "A-04"):
            with self.assertRaises(ControlError):
                self.gov.promote(action, "compliance", expected_revision=0)
        self.assertEqual(self.gov.stages()["A-04"]["critical_disagreements"], 1)

    def test_approval_stage_evidence_and_latest_100_demotion(self):
        reviews(self.gov)
        self.gov.promote("A-04", "compliance", expected_revision=0)
        reviews(self.gov, prefix="approval", revision=1)
        self.gov.promote("A-04", "compliance", expected_revision=1)
        reviews(self.gov, prefix="auto", count=3, revision=2, mismatches=3)
        self.assertEqual(self.gov.stages()["A-04"]["stage"], "autonomous")
        self.gov.record_review("A-04", Review("fourth-error", True, False, tier=0),
                               "reviewer", expected_revision=2)
        self.assertEqual(self.gov.stages()["A-04"]["stage"], "approval")
        self.gov.record_review("A-04", Review("failure", True, True, critical_failure=True, tier=0),
                               "reviewer", expected_revision=3)
        self.assertEqual(self.gov.stages()["A-04"]["stage"], "shadow")

    def test_human_ceiling_protective_override_and_no_production_authority(self):
        reviews(self.gov, "A-05")
        self.gov.promote("A-05", "compliance", expected_revision=0)
        with self.assertRaises(ControlError):
            self.gov.promote("A-05", "compliance", expected_revision=1)
        with self.assertRaises(ControlError):
            Governance(self.path).lower_override("A-05", Stage.SHADOW, "compliance", expected_revision=1)
        self.gov.lower_override("A-05", Stage.SHADOW, "compliance", expected_revision=1)
        self.assertEqual(self.gov.stages()["A-05"]["stage"], "shadow")

    def test_kill_dry_run_and_recovery_remain_shadow(self):
        reviews(self.gov)
        self.gov.promote("A-04", "compliance", expected_revision=0)
        self.gov.kill_switch(True)
        self.assertEqual(self.gov.stages()["A-04"]["stage"], "approval")
        self.gov.kill_switch(False)
        reopened = Governance(self.path, resolve_authority=authority)
        self.assertTrue(all(row["stage"] == "shadow" for row in reopened.stages().values()))
        self.gov.kill_switch(False)
        with self.assertRaises(ControlError):
            self.gov.recover("compliance", expected_epoch=0)
        with self.assertRaises(ControlError):
            self.gov.recover("reviewer", expected_epoch=1)
        self.gov.recover("compliance", expected_epoch=1)
        self.assertEqual(self.gov.stages()["A-04"]["stage"], "shadow")
        with self.assertRaises(ControlError):
            self.gov.promote("A-04", "compliance", expected_revision=1)

    def test_only_one_concurrent_case_review_is_counted(self):
        def submit(_):
            try:
                self.gov.record_review("A-04", Review("case", True, True, tier=0), "reviewer", expected_revision=0)
                return True
            except ControlError:
                return False
        with ThreadPoolExecutor(max_workers=2) as workers:
            self.assertEqual(sum(workers.map(submit, range(2))), 1)
        self.assertEqual(self.gov.stages()["A-04"]["cases"], 1)

    def test_demotions_use_new_distinct_completed_evidence_after_restart(self):
        reviews(self.gov)
        self.gov.promote("A-04", "compliance", expected_revision=0)
        reviews(self.gov, prefix="approval", revision=1)
        self.gov.promote("A-04", "compliance", expected_revision=1)
        for n in range(4):
            self.gov.record_review("A-04", Review(f"incomplete-{n}", True, False, tier=1,
                                                    completed=False), "reviewer", expected_revision=2)
        reviews(self.gov, prefix="auto", count=3, mismatches=3, revision=2)
        self.assertEqual(self.gov.stages()["A-04"]["stage"], "autonomous")
        self.gov.record_review("A-04", Review("completed-fourth", True, False, tier=1),
                               "reviewer", expected_revision=2)
        reopened = Governance(self.path, resolve_authority=authority)
        self.assertFalse(reopened.evaluate_demotion("A-04"))
        self.assertEqual(reopened.stages()["A-04"]["stage"], "approval")
        with self.assertRaises(ControlError):
            reopened.record_review("A-04", Review("completed-fourth", True, False, tier=1),
                                   "reviewer", expected_revision=3)
        self.assertEqual(reopened.stages()["A-03"]["stage"], "shadow")
        reopened.record_review("A-04", Review("new-case", True, True, tier=1), "reviewer", expected_revision=3)
        self.assertEqual(reopened.stages()["A-04"]["stage"], "shadow")

    def test_new_critical_event_for_reviewed_case_is_evaluated_once(self):
        reviews(self.gov)
        self.gov.promote("A-04", "compliance", expected_revision=0)
        event = Review("shadow-1", True, True, tier=1, critical_failure=True, completed=False,
                       critical_event="independent-critical-event")
        self.gov.record_review("A-04", event, "reviewer", expected_revision=1)
        self.assertEqual(self.gov.stages()["A-04"]["stage"], "shadow")
        reopened = Governance(self.path, resolve_authority=authority)
        with self.assertRaises(ControlError):
            reopened.record_review("A-04", event, "reviewer", expected_revision=2)
        self.assertFalse(reopened.evaluate_demotion("A-04"))

    def test_failed_stop_file_creation_falls_back_to_database_or_local_latch(self):
        reviews(self.gov)
        self.gov.promote("A-04", "compliance", expected_revision=0)
        with patch("builtins.open", side_effect=PermissionError):
            self.assertEqual(self.gov.kill_switch(False), {"ok": True})
        self.assertFalse(self.gov.stop_marker.exists())
        self.assertEqual(Governance(self.path).stages()["A-04"]["stage"], "shadow")
        self.gov.recover("compliance", expected_epoch=1)
        with patch("builtins.open", side_effect=PermissionError), patch.object(
            self.gov, "_persist_stop", return_value=(False, False)
        ):
            with self.assertRaisesRegex(ControlError, "this process only"):
                self.gov.kill_switch(False)
        self.assertTrue(self.gov.halted())

    def test_kill_latches_across_restart_when_audit_fails(self):
        reviews(self.gov)
        self.gov.promote("A-04", "compliance", expected_revision=0)
        with sqlite3.connect(self.path) as db:
            db.execute("DROP TABLE audit_records")
        with self.assertRaises(ControlError):
            self.gov.kill_switch(False)
        reopened = Governance(self.path, resolve_authority=authority)
        self.assertEqual(reopened.stages()["A-04"]["stage"], "shadow")
        with self.assertRaises(ControlError):
            reopened.promote("A-04", "compliance", expected_revision=2)

    def test_review_authority_follows_action_and_tier(self):
        cases = [("A-04", "support", 1, True), ("A-04", "support", 2, False), ("A-04", "senior", 2, True),
                 ("A-04", "senior", 3, False), ("A-04", "reviewer", 3, True), ("A-04", "manager", 3, True),
                 ("A-04", "support", None, False), ("A-04", "support", -1, False), ("A-04", "support", True, False),
                 ("A-06", "support", None, False), ("A-06", "senior", None, False), ("A-06", "reviewer", None, True),
                 ("A-07", "manager", None, False), ("A-07", "senior", None, True),
                 ("A-09", "manager", None, False), ("A-09", "fraud_head", None, True),
                 ("A-04", "fraud_head", 3, True), ("A-06", "ops_head", None, True),
                 ("A-07", "ops_head", None, False), ("A-11", "fraud_head", 0, False),
                 ("A-10", "manager", None, False), ("A-11", "senior", 2, True), ("A-11", "senior", 3, False),
                 ("A-11", "reviewer", 0, False), ("A-11", "ops_head", 3, True),
                 ("A-01", "compliance", None, False), ("A-04", "compliance", 0, False)]
        for number, (action, who, tier, permitted) in enumerate(cases):
            review = Review(f"authority-{number}", True, True, tier=tier)
            with self.subTest(action=action, who=who, tier=tier):
                if permitted:
                    self.gov.record_review(action, review, who, expected_revision=0)
                else:
                    with self.assertRaises(ControlError):
                        self.gov.record_review(action, review, who, expected_revision=0)

    def test_kill_survives_locked_database_and_restart(self):
        reviews(self.gov)
        self.gov.promote("A-04", "compliance", expected_revision=0)
        blocker = sqlite3.connect(self.path)
        blocker.execute("BEGIN IMMEDIATE")
        try:
            with self.assertRaises(ControlError):
                self.gov.kill_switch(False)
            self.assertEqual(self.gov.stages()["A-04"]["stage"], "shadow")
        finally:
            blocker.rollback()
            blocker.close()
        reopened = Governance(self.path, resolve_authority=authority)
        self.assertEqual(reopened.stages()["A-04"]["stage"], "shadow")
        reopened.recover("compliance", expected_epoch=1)
        self.assertFalse(reopened.stop_marker.exists())
        again = Governance(self.path, resolve_authority=authority)
        self.assertEqual(again.stages()["A-04"]["stage"], "shadow")
        with self.assertRaises(ControlError):
            again.promote("A-04", "compliance", expected_revision=1)
