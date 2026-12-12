"""Persistent write lifecycle for authorised, isolated A-04 fixture tests.

No simulator dispatcher is configured for this ledger. Live incident ownership,
emergency precedence and counted-action accounting must be resolved first.
"""

from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, ROUND_FLOOR
from hashlib import sha256
import json
from uuid import uuid4

from audit import canonical, verified_chain
from governance import ControlError, REVIEWERS, Stage
from policy_engine import Policy


@dataclass(frozen=True)
class HoldEvidence:
    case: str
    customer: str
    transaction: str
    simulated_day: date
    amount: Decimal
    amount_at_risk: Decimal
    confidence: Decimal
    band: str
    verified: bool
    owned: bool
    pending: bool
    handover_trigger: bool = False
    hours: int = 24


def _cents(amount):
    if type(amount) is not Decimal or not amount.is_finite() or amount <= 0:
        raise ControlError("Invalid MYR amount")
    cents = amount * 100
    if cents != cents.to_integral_value(rounding=ROUND_FLOOR):
        raise ControlError("Invalid fractional cents")
    return int(cents)


def emergency_candidate(*, verified, owned, pending, outgoing, band, amount, waiting_minutes,
                        reviewer_responded, safety_block, hours=24):
    """Report whether the documented conditions apply. Never grants execution authority."""
    rules = Policy().rules
    return (
        verified is True and owned is True and pending is True and outgoing is True and band in {"medium", "high"}
        and reviewer_responded is False and safety_block is False
        and type(amount) is Decimal and amount.is_finite() and 0 < amount <= rules["emergency_hold_max_myr"]
        and amount * 100 == (amount * 100).to_integral_value()
        and type(waiting_minutes) is int and waiting_minutes >= rules["response_targets_minutes"]["P1"]
        and type(hours) is int and 0 < hours <= rules["hold_max_hours"]
    )


def _reference(value):
    if type(value) is not str or not value:
        raise ControlError("Missing fixture identity reference")
    return sha256(value.encode()).hexdigest()


class FixtureWrites:
    def __init__(self, governance, *, approval_ttl, clock=lambda: datetime.now(timezone.utc),
                 lookup_outcome=None):
        """approval_ttl has no default: no approved source sets how long an approval stays valid."""
        if governance.resolve_authority is None:
            raise ControlError("Fixture authority is required")
        if type(approval_ttl) is not timedelta or approval_ttl <= timedelta(0):
            raise ControlError("A positive approval expiry is required")
        self.ttl = approval_ttl.total_seconds()
        self.clock = clock
        self.lookup_outcome = lookup_outcome
        self.governance = governance
        self.session = uuid4().hex
        self.rules = Policy().rules
        with governance.write() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS fixture_writes (
                operation TEXT PRIMARY KEY, case_ref TEXT NOT NULL, customer_ref TEXT NOT NULL,
                day TEXT NOT NULL, cents INTEGER NOT NULL, fingerprint TEXT NOT NULL,
                epoch INTEGER NOT NULL, revision INTEGER NOT NULL,
                status TEXT NOT NULL, since REAL NOT NULL
            )""")
            db.execute("""CREATE TABLE IF NOT EXISTS fixture_write_session (
                singleton INTEGER PRIMARY KEY CHECK (singleton=1), session TEXT NOT NULL,
                epoch INTEGER NOT NULL
            )""")
            db.execute("""CREATE TABLE IF NOT EXISTS fixture_proposals (
                operation TEXT PRIMARY KEY REFERENCES fixture_writes(operation),
                evidence TEXT NOT NULL, policy_version TEXT NOT NULL, tier INTEGER NOT NULL,
                revision INTEGER NOT NULL, session TEXT NOT NULL
            )""")
            for change in ("UPDATE", "DELETE"):
                db.execute(f"""CREATE TRIGGER IF NOT EXISTS fixture_proposals_no_{change.lower()}
                               BEFORE {change} ON fixture_proposals BEGIN
                               SELECT RAISE(ABORT,'proposal is immutable'); END""")
            db.execute("""CREATE TRIGGER IF NOT EXISTS fixture_proposals_no_replace
                          BEFORE INSERT ON fixture_proposals
                          WHEN EXISTS (SELECT 1 FROM fixture_proposals WHERE operation=NEW.operation)
                          BEGIN SELECT RAISE(ABORT,'proposal is immutable'); END""")

    def resume(self, credential, *, expected_epoch):
        """Named fixture recovery. A new dispatcher instance never inherits permission."""
        with self.governance.governed("fixture_dispatch_recovery") as db:
            operator = self.governance.authorise(credential, {"Chief Compliance Officer"})
            epoch, stopped = self.governance.control(db)
            if stopped or self.governance.halted() or epoch != expected_epoch:
                raise ControlError("Cannot resume with a stale or active stop")
            rows = db.execute("SELECT record FROM audit_records ORDER BY seq")
            if verified_chain(record for (record,) in rows)[2] is not None:
                raise ControlError("Audit integrity check failed")
            db.execute("""INSERT INTO fixture_write_session VALUES (1,?,?)
                          ON CONFLICT(singleton) DO UPDATE SET session=excluded.session,epoch=excluded.epoch""",
                       (self.session, epoch))
            self.governance.log(db, "fixture_dispatch_recovery", "authorised", authority=operator,
                                evidence={"epoch": epoch})

    def require_session(self, db, epoch):
        recovered = db.execute("SELECT session,epoch FROM fixture_write_session WHERE singleton=1").fetchone()
        if recovered != (self.session, epoch):
            raise ControlError("Named recovery is required before fixture dispatch")

    def expired(self, since):
        # A clock that moved backwards cannot establish freshness.
        return not 0 <= self.clock().timestamp() - since <= self.ttl

    def eligible(self, evidence):
        """Validate ordinary-hold evidence and derive its identity and fingerprint."""
        if not isinstance(evidence, HoldEvidence) or type(evidence.simulated_day) is not date:
            raise ControlError("Missing fixture evidence")
        case, customer, transaction = map(_reference, (evidence.case, evidence.customer, evidence.transaction))
        cents = _cents(evidence.amount)
        exposure = _cents(evidence.amount_at_risk)
        confidence = evidence.confidence
        if (evidence.verified is not True or evidence.owned is not True or evidence.pending is not True
                or evidence.handover_trigger is not False or evidence.band not in {"low", "medium"}
                or exposure < cents or exposure >= self.rules["amount_tiers"][1] * 100
                or type(confidence) is not Decimal or not confidence.is_finite()
                or not Decimal(str(self.rules["min_confidence"])) <= confidence <= 1
                or type(evidence.hours) is not int or not 0 < evidence.hours <= self.rules["hold_max_hours"]):
            raise ControlError("Fixture does not establish eligible ordinary hold")
        day = evidence.simulated_day.isoformat()
        # One hold per customer transaction, whichever case reports it.
        operation = _reference(canonical([customer, transaction, "A-04"]))
        fingerprint = canonical({
            "action": "A-04", "case_ref": case, "customer_ref": customer, "transaction_ref": transaction,
            "day": day, "hold_cents": cents, "exposure_cents": exposure, "confidence": str(confidence),
            "band": evidence.band, "hours": evidence.hours, "verified": evidence.verified,
            "owned": evidence.owned, "pending": evidence.pending, "handover_trigger": evidence.handover_trigger,
        })
        return operation, case, customer, day, cents, exposure, confidence, fingerprint

    def reserve_hold(self, evidence):
        with self.governance.governed("write_reservation", "A-04") as db:
            operation, case, customer, day, cents, exposure, confidence, fingerprint = self.eligible(evidence)
            existing = db.execute("SELECT fingerprint FROM fixture_writes WHERE operation=?", (operation,)).fetchone()
            if existing:
                if existing[0] != fingerprint:
                    raise ControlError("Transaction already reserved by another case or with different inputs")
                return operation
            stage, revision = self.governance.position(db, "A-04")
            epoch, stopped = self.governance.control(db)
            self.require_session(db, epoch)
            if stopped or self.governance.halted() or stage == Stage.SHADOW:
                raise ControlError("Account execution blocked in Shadow or while stopped")
            if stage == Stage.AUTONOMOUS and (
                cents > self.rules["solo_hold_max_myr"] * 100
                or confidence < Decimal(str(self.rules["solo_confidence"]))
                or (exposure >= self.rules["amount_tiers"][0] * 100
                    and (evidence.band != "low" or exposure > self.rules["solo_hold_max_myr"] * 100))
            ):
                raise ControlError("Ordinary autonomous eligibility not established")
            # A stale unstarted reservation cannot have touched the remote service.
            db.execute("""UPDATE fixture_writes SET status='cancelled'
                          WHERE status IN ('reserved','approved') AND (epoch<>? OR revision<>? OR
                          NOT EXISTS (SELECT 1 FROM fixture_proposals p
                                      WHERE p.operation=fixture_writes.operation AND p.session=?))""",
                       (epoch, revision, self.session))
            now = self.clock().timestamp()
            db.execute("""UPDATE fixture_writes SET status='expired'
                          WHERE since<? AND status IN ('reserved','approved')""", (now - self.ttl,))
            active = ("reserved", "approved", "in_flight", "unknown", "applied")
            marks = ",".join("?" for _ in active)
            day_count, day_value = db.execute(
                f"""SELECT COUNT(*), COALESCE(SUM(cents),0) FROM fixture_writes
                    WHERE customer_ref=? AND (day=? OR status IN ('in_flight','unknown'))
                    AND status IN ({marks})""",
                (customer, day, *active)).fetchone()
            case_count = db.execute(
                f"SELECT COUNT(*) FROM fixture_writes WHERE case_ref=? AND status IN ({marks})", (case, *active)
            ).fetchone()[0]
            if (day_count >= self.rules["hold_count_per_day"] or case_count >= self.rules["case_action_limit"]
                    or day_value + cents > self.rules["hold_total_per_day_myr"] * 100):
                raise ControlError("Fixture action cap would be exceeded")
            db.execute("INSERT INTO fixture_writes VALUES (?,?,?,?,?,?,?,?,?,?)",
                       (operation, case, customer, day, cents, fingerprint, epoch, revision, "reserved", now))
            tier = sum(exposure >= threshold * 100 for threshold in self.rules["amount_tiers"])
            db.execute("INSERT INTO fixture_proposals VALUES (?,?,?,?,?,?)",
                       (operation, fingerprint, self.rules["version"], tier, revision, self.session))
            self.governance.log(db, "write_reservation", "fixture_reserved", catalogue="A-04",
                                stage=stage, evidence={"operation_ref": operation})
        return operation

    def current(self, db, operation):
        row = db.execute("""SELECT w.epoch,w.revision,w.status,p.tier,p.evidence FROM fixture_writes w
                            JOIN fixture_proposals p ON p.operation=w.operation
                            WHERE w.operation=? AND w.fingerprint=p.evidence AND w.revision=p.revision
                            AND p.policy_version=? AND p.session=?""",
                         (operation, self.rules["version"], self.session)).fetchone()
        epoch, stopped = self.governance.control(db)
        self.require_session(db, epoch)
        stage, revision = self.governance.position(db, "A-04")
        if (row is None or stopped or self.governance.halted()
                or row[:2] != (epoch, revision) or stage == Stage.SHADOW):
            raise ControlError("Unrecognised, stale or stopped write reservation")
        try:
            exposure = json.loads(row[4])["exposure_cents"]
            tier = sum(exposure >= threshold * 100 for threshold in self.rules["amount_tiers"])
        except (TypeError, ValueError, KeyError):
            raise ControlError("Stored proposal evidence is invalid") from None
        if tier != row[3]:
            raise ControlError("Stored amount tier conflicts with proposal evidence")
        return stage, row[2], tier

    def decide(self, operation, approved, credential):
        with self.governance.governed("hold_review", "A-04") as db:
            stage, status, tier = self.current(db, operation)
            reviewers = {role for role, ceiling in REVIEWERS["A-04"].items() if tier <= ceiling}
            approver = self.governance.authorise(credential, reviewers)
            since = db.execute("SELECT since FROM fixture_writes WHERE operation=?", (operation,)).fetchone()[0]
            if stage != Stage.APPROVAL or status != "reserved" or type(approved) is not bool or self.expired(since):
                raise ControlError("No current approval request")
            outcome = "approved" if approved else "rejected"
            # An approval gets its own validity window; the request had to be fresh to receive it.
            db.execute("UPDATE fixture_writes SET status=?, since=? WHERE operation=?",
                       (outcome, self.clock().timestamp(), operation))
            self.governance.log(db, "hold_review", outcome, catalogue="A-04", stage=stage,
                                authority=approver, evidence={"operation_ref": operation})

    def claim(self, operation, evidence):
        """Commit dispatch intent before a trusted fixture would call its fake remote.

        evidence must be read afresh by the trusted caller. Any change cancels the reservation.
        """
        with self.governance.governed("write_dispatch", "A-04") as db:
            stage, status, _ = self.current(db, operation)
            expected = "approved" if stage == Stage.APPROVAL else "reserved"
            if status != expected:
                raise ControlError("Approval missing or dispatch already attempted")
            fingerprint, since = db.execute("SELECT fingerprint,since FROM fixture_writes WHERE operation=?",
                                            (operation,)).fetchone()
            try:
                fresh = self.eligible(evidence)
                unchanged = (fresh[0], fresh[-1]) == (operation, fingerprint)
            except ControlError:
                unchanged = False
            refusal = "expired" if self.expired(since) else None if unchanged else "cancelled"
            rows = db.execute("SELECT record FROM audit_records ORDER BY seq")
            if verified_chain(record for (record,) in rows)[2] is not None:
                raise ControlError("Audit integrity check failed")
            # A stop can arrive while the chain is being checked under this lock.
            if self.governance.halted():
                raise ControlError("Stopped during dispatch preparation")
            db.execute("UPDATE fixture_writes SET status=? WHERE operation=?",
                       (refusal or "in_flight", operation))
            self.governance.log(db, "write_dispatch", "refused" if refusal else "fixture_claimed",
                                catalogue="A-04", stage=stage,
                                evidence={"operation_ref": operation, **({"reason": refusal} if refusal else {})})
        # Raised after commit so the dead reservation and its audit record persist.
        if refusal:
            raise ControlError("Approval expired or evidence changed")
        # The claim transaction may have overlapped a stop signal. This is still
        # before returning dispatch intent and therefore local proof of no send.
        if self.governance.halted():
            with self.governance.write() as db:
                db.execute("UPDATE fixture_writes SET status='cancelled' WHERE operation=? AND status='in_flight'",
                           (operation,))
                self.governance.log(db, "write_dispatch", "refused", catalogue="A-04",
                                    evidence={"operation_ref": operation, "reason": "stop_before_dispatch"})
            raise ControlError("Stopped before dispatch")

    def outcome(self, operation, applied):
        with self.governance.governed("write_outcome", "A-04") as db:
            if applied is not None and type(applied) is not bool:
                raise ControlError("Invalid fixture outcome")
            # A negative dispatch result can still follow an accepted remote operation.
            result = "applied" if applied is True else "unknown"
            updated = db.execute("""UPDATE fixture_writes SET status=? WHERE operation=? AND status='in_flight'""",
                                 (result, operation)).rowcount
            if updated != 1:
                raise ControlError("No in-flight write")
            self.governance.log(db, "write_outcome", result, catalogue="A-04",
                                evidence={"operation_ref": operation})

    def reconcile(self, operation, applied, credential):
        with self.governance.governed("write_reconciled", "A-04") as db:
            reviewer = self.governance.authorise(credential, {"Fraud Analyst", "Manager"})
            if type(applied) is not bool:
                raise ControlError("Definitive evidence is required")
            if not applied:
                # Adapter evidence must be a final no-effect result for this exact
                # operation. A missing ticket, timeout or pending result is unknown.
                try:
                    confirmed = self.lookup_outcome is not None and self.lookup_outcome(operation) is False
                except (OSError, ValueError):
                    confirmed = False
                if not confirmed:
                    raise ControlError("Authoritative no-effect evidence for this operation is required")
            result = "applied" if applied else "no_effect"
            updated = db.execute("""UPDATE fixture_writes SET status=? WHERE operation=?
                                   AND status IN ('unknown','in_flight')""", (result, operation)).rowcount
            if updated != 1:
                raise ControlError("No unresolved write")
            self.governance.log(db, "write_reconciled", result, catalogue="A-04", authority=reviewer,
                                evidence={"operation_ref": operation})
