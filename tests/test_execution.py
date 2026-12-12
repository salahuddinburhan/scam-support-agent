from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
import json
import sqlite3
from tempfile import TemporaryDirectory
from threading import Event
import unittest
from unittest.mock import patch

from audit import AuditLog
import execution
from execution import FixtureWrites, HoldEvidence, emergency_candidate
from governance import ControlError, Governance
from test_governance import authority, reviews


class ExecutionTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name, "state.db")
        self.gov = Governance(self.path, resolve_authority=authority)
        self.now = datetime(2026, 12, 10, tzinfo=timezone.utc)
        self.writes = self.fixture(self.gov)
        self.writes.resume("compliance", expected_epoch=0)
        self.hold = HoldEvidence("case", "customer", "transfer-a", date(2026, 12, 10),
                                 Decimal(300), Decimal(350), Decimal(".85"), "low", True, True, True)

    def fixture(self, governance):
        # The ten-minute expiry is test data, not an approved business value.
        return FixtureWrites(governance, approval_ttl=timedelta(minutes=10), clock=lambda: self.now)

    def approval(self):
        reviews(self.gov)
        self.gov.promote("A-04", "compliance", expected_revision=0)

    def apply(self, evidence):
        op = self.writes.reserve_hold(evidence)
        self.writes.decide(op, True, "support")
        self.writes.claim(op, evidence)
        self.writes.outcome(op, True)
        return op

    def test_shadow_rejection_stale_approval_and_kill_with_pending(self):
        with self.assertRaises(ControlError):
            self.writes.reserve_hold(self.hold)
        self.approval()
        rejected = self.writes.reserve_hold(self.hold)
        with self.assertRaises(ControlError):
            self.writes.claim(rejected, self.hold)
        self.writes.decide(rejected, False, "support")
        with self.assertRaises(ControlError):
            self.writes.claim(rejected, self.hold)
        candidate = self.writes.reserve_hold(replace(self.hold, transaction="transfer-b"))
        with self.assertRaises(ControlError):
            self.writes.decide(candidate, True, "compliance")
        self.writes.decide(candidate, True, "support")
        self.gov.kill_switch(False)
        self.gov.recover("compliance", expected_epoch=1)
        with self.assertRaises(ControlError):
            self.writes.claim(candidate, replace(self.hold, transaction="transfer-b"))

    def test_concurrency_restart_unknown_and_explicit_fixture_reconciliation(self):
        self.approval()
        op = self.writes.reserve_hold(self.hold)
        self.assertEqual(self.writes.reserve_hold(self.hold), op)
        with self.assertRaises(ControlError):
            self.writes.reserve_hold(replace(self.hold, amount=Decimal(299)))
        self.writes.decide(op, True, "support")

        def claim(_):
            try:
                self.writes.claim(op, self.hold)
                return True
            except ControlError:
                return False
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sum(pool.map(claim, range(2))), 1)
        resumed = self.fixture(Governance(self.path, resolve_authority=authority))
        with self.assertRaises(ControlError):
            resumed.claim(op, self.hold)
        resumed.outcome(op, None)
        with self.assertRaises(ControlError):
            resumed.claim(op, self.hold)
        with self.assertRaises(ControlError):
            resumed.reconcile(op, False, "support")
        resumed.reconcile(op, True, "reviewer")
        with self.assertRaises(ControlError):
            resumed.claim(op, self.hold)

    def test_cross_case_total_count_and_case_limit(self):
        self.approval()
        self.apply(replace(self.hold, amount=Decimal(500), amount_at_risk=Decimal(500)))
        self.apply(replace(self.hold, case="other-case", transaction="b", amount=Decimal(500),
                           amount_at_risk=Decimal(500)))
        with self.assertRaises(ControlError):
            self.writes.reserve_hold(replace(self.hold, case="any-case", transaction="c"))
        self.apply(replace(self.hold, simulated_day=date(2026, 12, 11), transaction="d"))
        self.apply(replace(self.hold, simulated_day=date(2026, 12, 11), transaction="e"))
        self.apply(replace(self.hold, simulated_day=date(2026, 12, 11), transaction="f"))
        with self.assertRaises(ControlError):
            self.writes.reserve_hold(replace(self.hold, case="fresh-case", transaction="g",
                                             amount=Decimal(1), simulated_day=date(2026, 12, 11)))
        self.apply(replace(self.hold, simulated_day=date(2026, 12, 12), transaction="h"))
        with self.assertRaises(ControlError):
            self.writes.reserve_hold(replace(self.hold, simulated_day=date(2026, 12, 12), transaction="i"))

    def test_autonomous_fixture_enforces_threshold_and_no_actual_dispatch(self):
        self.approval()
        reviews(self.gov, prefix="approval", revision=1)
        self.gov.promote("A-04", "compliance", expected_revision=1)
        for evidence in (replace(self.hold, confidence=Decimal(".849")),
                         replace(self.hold, amount=Decimal(501), amount_at_risk=Decimal(501)),
                         replace(self.hold, band="medium"),
                         replace(self.hold, verified=False)):
            with self.assertRaises(ControlError):
                self.writes.reserve_hold(evidence)
        op = self.writes.reserve_hold(self.hold)
        self.writes.claim(op, self.hold)
        self.writes.outcome(op, True)

    def test_same_transaction_cannot_be_reserved_under_another_case(self):
        self.approval()
        op = self.writes.reserve_hold(self.hold)
        with self.assertRaises(ControlError):
            self.writes.reserve_hold(replace(self.hold, case="repeat-contact"))
        self.assertEqual(self.writes.reserve_hold(self.hold), op)
        with self.gov.write() as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM fixture_writes").fetchone()[0], 1)

    def test_decision_and_approval_expire(self):
        self.approval()
        op = self.writes.reserve_hold(self.hold)
        self.now += timedelta(minutes=10, seconds=1)
        with self.assertRaises(ControlError):
            self.writes.decide(op, True, "support")
        other = replace(self.hold, transaction="transfer-b")
        late = self.writes.reserve_hold(other)
        self.now += timedelta(minutes=10)
        self.writes.decide(late, True, "support")
        self.now += timedelta(minutes=10, seconds=1)
        with self.assertRaises(ControlError):
            self.writes.claim(late, other)

    def test_expired_reservations_release_cap_space(self):
        self.approval()
        for name in ("a", "b", "c"):
            self.writes.reserve_hold(replace(self.hold, transaction=name))
        self.now += timedelta(minutes=11)
        self.writes.reserve_hold(replace(self.hold, transaction="d"))

    def test_clock_running_backwards_fails_closed(self):
        self.approval()
        op = self.writes.reserve_hold(self.hold)
        self.writes.decide(op, True, "support")
        self.now -= timedelta(seconds=1)
        with self.assertRaises(ControlError):
            self.writes.claim(op, self.hold)

    def test_changed_evidence_cancels_the_approval(self):
        self.approval()
        for number, change in enumerate(({"pending": False}, {"verified": False}, {"owned": False},
                                         {"handover_trigger": True}, {"band": "medium"},
                                         {"amount": Decimal(299)}, {"case": "other"})):
            original = replace(self.hold, transaction=f"t{number}", amount=Decimal(100))
            op = self.writes.reserve_hold(original)
            self.writes.decide(op, True, "support")
            with self.subTest(change=change):
                with self.assertRaises(ControlError):
                    self.writes.claim(op, replace(original, **change))
                # The old approval stays dead even if the facts appear to revert.
                with self.assertRaises(ControlError):
                    self.writes.claim(op, original)

    def test_expiry_must_be_supplied(self):
        with self.assertRaises(TypeError):
            FixtureWrites(self.gov)
        with self.assertRaises(ControlError):
            FixtureWrites(self.gov, approval_ttl=timedelta(0))

    def test_every_refusal_is_audited_once(self):
        def refused():
            return sum('"outcome":"refused"' in line for line in AuditLog(self.path).export().splitlines())

        self.approval()
        op = self.writes.reserve_hold(self.hold)
        for call in (lambda: self.writes.reserve_hold(replace(self.hold, owned=False, transaction="b")),
                     lambda: self.writes.reserve_hold(replace(self.hold, case="other")),
                     lambda: self.writes.decide(op, True, "compliance"),
                     lambda: self.writes.claim(op, self.hold),
                     lambda: self.writes.outcome(op, True),
                     lambda: self.writes.outcome(op, "yes"),
                     lambda: self.writes.reconcile(op, True, "support"),
                     lambda: self.writes.reconcile(op, True, "reviewer")):
            before = refused()
            with self.assertRaises(ControlError):
                call()
            self.assertEqual(refused(), before + 1)

    def test_emergency_preview_boundary_and_exclusions(self):
        facts = dict(verified=True, owned=True, pending=True, outgoing=True, band="medium", amount=Decimal(1000),
                     waiting_minutes=5, reviewer_responded=False, safety_block=False)
        self.assertTrue(emergency_candidate(**facts))
        self.assertTrue(emergency_candidate(**(facts | {"amount": Decimal(900), "waiting_minutes": 6})))
        for changed in ({"waiting_minutes": 4}, {"amount": Decimal("1000.01")}, {"pending": False},
                        {"outgoing": False}, {"outgoing": None}, {"amount": Decimal("900.005")},
                        {"verified": False}, {"owned": False}, {"reviewer_responded": True},
                        {"safety_block": True}, {"hours": 25}, {"band": "low"}):
            self.assertFalse(emergency_candidate(**(facts | changed)))

    def test_negative_dispatch_result_retains_cap_until_authoritative_reconciliation(self):
        self.approval()
        first = replace(self.hold, amount=Decimal(500), amount_at_risk=Decimal(500))
        op = self.writes.reserve_hold(first)
        self.writes.decide(op, True, "support")
        self.writes.claim(op, first)
        self.writes.outcome(op, False)
        resumed = self.fixture(Governance(self.path, resolve_authority=authority))
        with self.assertRaises(ControlError):
            resumed.reconcile(op, False, "reviewer")
        self.apply(replace(first, transaction="b", simulated_day=date(2026, 12, 11)))
        resumed.resume("compliance", expected_epoch=0)
        third = replace(first, transaction="c", simulated_day=date(2026, 12, 11))
        with self.assertRaises(ControlError):
            resumed.reserve_hold(third)
        witnessed = FixtureWrites(resumed.governance, approval_ttl=timedelta(minutes=10),
                                  clock=lambda: self.now,
                                  lookup_outcome=lambda operation: False if operation == op else None)
        witnessed.reconcile(op, False, "reviewer")
        witnessed.resume("compliance", expected_epoch=0)
        self.assertTrue(witnessed.reserve_hold(third))

    def test_kill_during_final_dispatch_check_blocks_concurrent_claims(self):
        self.approval()
        op = self.writes.reserve_hold(self.hold)
        self.writes.decide(op, True, "support")
        checking = Event()
        proceed = Event()
        original = execution.verified_chain

        def pause_after_integrity_check(records):
            result = original(records)
            checking.set()
            self.assertTrue(proceed.wait(3))
            return result

        with patch("execution.verified_chain", side_effect=pause_after_integrity_check):
            with ThreadPoolExecutor(max_workers=3) as pool:
                first = pool.submit(self.writes.claim, op, self.hold)
                try:
                    self.assertTrue(checking.wait(3))
                    stop = pool.submit(self.gov.kill_switch, False)
                    self.assertTrue(self.gov.local_stop.wait(3))
                    duplicate = pool.submit(self.writes.claim, op, self.hold)
                finally:
                    proceed.set()
                for claim in (first, duplicate):
                    with self.assertRaises(ControlError):
                        claim.result(timeout=5)
                self.assertEqual(stop.result(timeout=5), {"ok": True})
        records = [line for line in AuditLog(self.path).export().splitlines() if '"action":"write_dispatch"' in line]
        self.assertEqual(len(records), 2)
        self.assertTrue(all('"outcome":"refused"' in line for line in records))

    def test_cancelled_dispatch_audited_as_one_refusal(self):
        self.approval()
        op = self.writes.reserve_hold(self.hold)
        self.writes.decide(op, True, "support")
        with self.assertRaises(ControlError):
            self.writes.claim(op, replace(self.hold, pending=False))
        entries = [line for line in AuditLog(self.path).export().splitlines() if '"action":"write_dispatch"' in line]
        self.assertEqual(len(entries), 1)
        self.assertIn('"outcome":"refused"', entries[0])

    def test_stop_overlapping_dispatch_intent_commit_prevents_dispatch(self):
        self.approval()
        op = self.writes.reserve_hold(self.hold)
        self.writes.decide(op, True, "support")
        original = self.gov.log

        def log(db, action, outcome, **kwargs):
            original(db, action, outcome, **kwargs)
            if action == "write_dispatch" and outcome == "fixture_claimed":
                self.gov.local_stop.set()  # First step of the kill switch.

        with patch.object(self.gov, "log", side_effect=log):
            with self.assertRaisesRegex(ControlError, "Stopped before dispatch"):
                self.writes.claim(op, self.hold)
        entries = AuditLog(self.path).export().splitlines()
        self.assertEqual(sum('"reason":"stop_before_dispatch"' in line and '"outcome":"refused"' in line
                             for line in entries), 1)

    def test_review_is_bound_to_immutable_proposal_with_derived_tier(self):
        self.approval()
        evidence = replace(self.hold, amount=Decimal(99), amount_at_risk=Decimal(100))
        operation = self.writes.reserve_hold(evidence)
        with self.gov.write() as db:
            row = db.execute("SELECT * FROM fixture_proposals WHERE operation=?", (operation,)).fetchone()
            self.assertEqual(row[2:5], ("1.0", 1, 1))
            self.assertEqual(json.loads(row[1])["exposure_cents"], 10000)
            for sql, args in (("UPDATE fixture_proposals SET tier=0 WHERE operation=?", (operation,)),
                              ("DELETE FROM fixture_proposals WHERE operation=?", (operation,)),
                              ("INSERT OR REPLACE INTO fixture_proposals VALUES (?,?,?,?,?,?)", row)):
                with self.assertRaises(sqlite3.IntegrityError):
                    db.execute(sql, args)
        self.writes.decide(operation, True, "support")
        self.writes.claim(operation, evidence)

    def test_restart_interlock_requires_authority_and_does_not_inherit_approval(self):
        self.approval()
        operation = self.writes.reserve_hold(self.hold)
        self.writes.decide(operation, True, "support")
        resumed = self.fixture(Governance(self.path, resolve_authority=authority))
        new_evidence = replace(self.hold, transaction="new")
        with self.assertRaises(ControlError):
            resumed.reserve_hold(new_evidence)
        for identity, epoch in (("reviewer", 0), ("compliance", 1)):
            with self.assertRaises(ControlError):
                resumed.resume(identity, expected_epoch=epoch)
        resumed.resume("compliance", expected_epoch=0)
        with self.assertRaises(ControlError):
            resumed.claim(operation, self.hold)
        with self.assertRaises(ControlError):
            self.writes.claim(operation, self.hold)
        fresh_operation = resumed.reserve_hold(new_evidence)
        resumed.decide(fresh_operation, True, "support")
        resumed.claim(fresh_operation, new_evidence)
