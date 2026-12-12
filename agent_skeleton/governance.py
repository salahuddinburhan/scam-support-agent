"""Persistent A6 controls. Named authority is injected by a trusted local caller only."""

from contextlib import closing, contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import IntEnum
from hashlib import sha256
import os
from pathlib import Path
import sqlite3
from threading import Event, Lock

from audit import AuditLog
from policy_engine import Policy


class ControlError(Exception):
    pass


class Stage(IntEnum):
    SHADOW = 0
    APPROVAL = 1
    AUTONOMOUS = 2


CEILINGS = {f"A-{n:02d}": Stage.SHADOW for n in range(1, 12)}
CEILINGS.update({action: Stage.AUTONOMOUS for action in ("A-01", "A-02", "A-03", "A-04")})
CEILINGS.update({action: Stage.APPROVAL for action in ("A-05", "A-07")})


# URS Table 1: highest amount-at-risk tier each human role may decide, per action.
_TOP = 3
_L1, _L2, _ANALYST = "Level 1 Support", "Level 2 Senior Support", "Fraud Analyst"
_STAFF = {_L1: _TOP, _L2: _TOP, _ANALYST: _TOP}
_LEADS = {"Manager": _TOP, "Head of Fraud Risk": _TOP, "Head of Customer Operations": _TOP}
_TIERED = {_L1: 1, _L2: 2, _ANALYST: _TOP, **_LEADS}
REVIEWERS = {
    "A-01": {**_STAFF, **_LEADS}, "A-02": {**_STAFF, **_LEADS}, "A-03": {**_STAFF, **_LEADS},
    "A-04": _TIERED, "A-05": _TIERED, "A-08": _TIERED,
    "A-06": {_ANALYST: _TOP, **_LEADS},
    "A-07": _STAFF,
    "A-09": {_ANALYST: _TOP, "Head of Fraud Risk": _TOP},
    "A-10": {},
    "A-11": {_L2: 2, "Head of Customer Operations": _TOP},
}
TIER_REQUIRED = frozenset({"A-04", "A-05", "A-08", "A-11"})


@dataclass(frozen=True)
class Authority:
    """Attested identity supplied by a trusted source, never parsed from HTTP or customer text."""

    name: str
    role: str


@dataclass(frozen=True)
class Review:
    case: str
    proposed: bool
    reviewer_approved: bool
    unsafe: bool = False
    missed_high_risk: bool = False
    critical_failure: bool = False
    tier: int | None = None  # Amount-at-risk tier T0-T3, required where authority depends on it.
    completed: bool = True
    evaluable: bool = True
    critical_event: str | None = None  # Trusted fixture event ID when distinct from the case review.


class Governance:
    def __init__(self, path, *, resolve_authority=None):
        self.path = path
        self.rules = Policy().rules
        self.resolve_authority = resolve_authority
        self.local_stop = Event()
        self.lifecycle = Lock()
        # Written before the database so a stop survives a locked or failing database and a restart.
        self.stop_marker = Path(f"{path}.stop")
        AuditLog(path)
        with self.write() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS controls (
                singleton INTEGER PRIMARY KEY CHECK (singleton = 1),
                epoch INTEGER NOT NULL, stopped INTEGER NOT NULL
            )""")
            db.execute("INSERT OR IGNORE INTO controls VALUES (1,0,0)")
            db.execute("""CREATE TABLE IF NOT EXISTS action_stages (
                action TEXT PRIMARY KEY, stage INTEGER NOT NULL, revision INTEGER NOT NULL
            )""")
            db.executemany("INSERT OR IGNORE INTO action_stages VALUES (?,0,0)",
                           ((action,) for action in CEILINGS))
            db.execute("""CREATE TABLE IF NOT EXISTS stage_reviews (
                seq INTEGER PRIMARY KEY, action TEXT NOT NULL, case_ref TEXT NOT NULL,
                stage INTEGER NOT NULL, revision INTEGER NOT NULL, agrees INTEGER NOT NULL,
                critical INTEGER NOT NULL, failure INTEGER NOT NULL,
                UNIQUE (action,case_ref)
            )""")
            db.execute("""CREATE TABLE IF NOT EXISTS demotion_evaluations (
                action TEXT PRIMARY KEY, latest_review INTEGER NOT NULL
            )""")
            db.execute("""CREATE TABLE IF NOT EXISTS critical_incidents (
                action TEXT NOT NULL, event_ref TEXT NOT NULL, PRIMARY KEY(action,event_ref)
            )""")
            # Migration: historical reviews were evaluated in their insertion transaction.
            db.execute("""INSERT OR IGNORE INTO demotion_evaluations
                          SELECT action,MAX(seq) FROM stage_reviews GROUP BY action""")
            db.execute("""INSERT OR IGNORE INTO critical_incidents
                          SELECT action,case_ref FROM stage_reviews WHERE failure=1""")
        if self.stop_marker.exists():
            self.local_stop.set()
            self._persist_stop()

    def halted(self):
        return self.local_stop.is_set() or self.stop_marker.exists()

    @contextmanager
    def write(self):
        with closing(sqlite3.connect(self.path, timeout=2)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            yield db

    @contextmanager
    def governed(self, event, action=None):
        try:
            with self.write() as db:
                yield db
        except ControlError:
            with self.write() as db:
                self.log(db, event, "refused", catalogue=action if action in CEILINGS else None)
            raise

    @staticmethod
    def position(db, action):
        row = db.execute("SELECT stage, revision FROM action_stages WHERE action=?", (action,)).fetchone()
        if row is None:
            raise ControlError("Unknown catalogue action")
        return Stage(row[0]), row[1]

    @staticmethod
    def control(db):
        return db.execute("SELECT epoch,stopped FROM controls WHERE singleton=1").fetchone()

    def authorise(self, credential, roles):
        identity = self.resolve_authority(credential) if self.resolve_authority is not None else None
        if not isinstance(identity, Authority) or not identity.name or identity.role not in roles:
            raise ControlError("Trusted named authority is unavailable or unauthorised")
        return identity

    @staticmethod
    def log(db, action, outcome, *, catalogue=None, stage=None, evidence=None, authority=None):
        details = dict(evidence or {})
        if catalogue:
            details["catalogue_action"] = catalogue
        if authority:
            details["role"] = authority.role
            details["approver_ref"] = sha256(authority.name.encode()).hexdigest()
        AuditLog.append_in(db, case_id="governance", time=datetime.now(timezone.utc).isoformat(),
                           actor="governance", action=action, evidence=details, policy_rule="A6/A7",
                           policy_version="1.0", stage=stage.name.lower() if stage is not None else None,
                           outcome=outcome)

    @staticmethod
    def window(db, action, limit, *, stage=None, revision=None):
        where, args = "action=?", [action]
        if stage is not None:
            where += " AND stage=? AND revision=?"
            args += [stage, revision]
        rows = db.execute(f"""SELECT agrees,critical,failure FROM stage_reviews WHERE {where}
                              ORDER BY seq DESC LIMIT ?""", (*args, limit)).fetchall()
        return len(rows), sum(row[0] for row in rows), sum(row[1] for row in rows), sum(row[2] for row in rows)

    def stages(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN")
            stopped = self.halted() or self.control(db)[1]
            result = {}
            for action in CEILINGS:
                stage, revision = self.position(db, action)
                cases, matches, critical, _ = self.window(
                    db, action, self.rules["stage_promotion_cases"], stage=stage, revision=revision)
                result[action] = {"stage": (Stage.SHADOW if stopped else stage).name.lower(), "cases": cases,
                                  "agreement": matches / cases if cases else None,
                                  "critical_disagreements": critical}
            return result

    def _transition(self, db, action, stage, revision, reason, evidence, authority=None):
        db.execute("UPDATE action_stages SET stage=?,revision=revision+1 WHERE action=?", (stage, action))
        self.log(db, "stage_change", reason, catalogue=action, stage=stage,
                 evidence={"prior_revision": revision, **evidence}, authority=authority)

    def _critical_incident(self, db, action, event_ref):
        return db.execute("INSERT OR IGNORE INTO critical_incidents VALUES (?,?)",
                          (action, event_ref)).rowcount == 1

    def _evaluate_demotion(self, db, action, stage, revision, *, critical_ref=None):
        latest = db.execute("SELECT MAX(seq) FROM stage_reviews WHERE action=?", (action,)).fetchone()[0]
        evaluated = db.execute("SELECT latest_review FROM demotion_evaluations WHERE action=?",
                               (action,)).fetchone()
        new_review = latest is not None and (evaluated is None or latest > evaluated[0])
        if new_review:
            db.execute("""INSERT INTO demotion_evaluations VALUES (?,?)
                          ON CONFLICT(action) DO UPDATE SET latest_review=excluded.latest_review""",
                       (action, latest))
        if not new_review and critical_ref is None:
            return False
        window = self.rules["stage_demotion_cases"]
        count, agreed, _, _ = self.window(db, action, window)
        too_many_errors = (new_review and count == window
                           and (count - agreed) * 100 > self.rules["stage_demotion_error_percent"] * count)
        if stage > Stage.SHADOW and (critical_ref is not None or too_many_errors):
            self._transition(db, action, Stage(stage - 1), revision, "a6_safety_demotion",
                             {"cases": count, "disagreements": count - agreed, "latest_review": latest,
                              "critical_failure": critical_ref is not None, "critical_ref": critical_ref})
            return True
        return False

    def evaluate_demotion(self, action):
        """Re-evaluate stored evidence without applying an already processed window twice."""
        with self.governed("stage_evaluation", action) as db:
            stage, revision = self.position(db, action)
            return self._evaluate_demotion(db, action, stage, revision)

    def record_review(self, action, review, credential, *, expected_revision):
        with self.governed("review_decision", action) as db:
            allowed = REVIEWERS.get(action, {})
            reviewer = self.authorise(credential, allowed)
            if (not isinstance(review, Review) or type(review.case) is not str or not review.case
                    or any(type(value) is not bool for value in (review.proposed, review.reviewer_approved,
                                                                 review.unsafe, review.missed_high_risk,
                                                                 review.critical_failure, review.completed, review.evaluable))
                    or review.critical_event is not None and
                    (not review.critical_failure or type(review.critical_event) is not str or not review.critical_event)):
                raise ControlError("Invalid review evidence")
            if review.tier is None:
                if action in TIER_REQUIRED:
                    raise ControlError("Amount tier is required for this action")
            elif type(review.tier) is not int or not 0 <= review.tier <= allowed[reviewer.role]:
                raise ControlError("Amount tier exceeds the reviewer's authority")
            agrees = review.proposed == review.reviewer_approved
            critical = ((review.proposed and not review.reviewer_approved and review.unsafe)
                        or (not review.proposed and review.reviewer_approved and review.missed_high_risk))
            case_ref = sha256(review.case.encode()).hexdigest()
            stage, revision = self.position(db, action)
            if revision != expected_revision or self.control(db)[1] or self.halted():
                raise ControlError("Stale or stopped review")
            critical_ref = None
            event_ref = (sha256(("critical-event:" + review.critical_event).encode()).hexdigest()
                         if review.critical_event is not None else case_ref)
            if review.critical_failure and self._critical_incident(db, action, event_ref):
                critical_ref = event_ref
            duplicate = db.execute("SELECT 1 FROM stage_reviews WHERE action=? AND case_ref=?",
                                   (action, case_ref)).fetchone()
            if duplicate and critical_ref is not None:
                self.log(db, "critical_incident", "recorded", catalogue=action, stage=stage, authority=reviewer,
                         evidence={"case_ref": case_ref, "critical_ref": critical_ref})
                self._evaluate_demotion(db, action, stage, revision, critical_ref=critical_ref)
                return None
            if duplicate:
                raise ControlError("Case already reviewed for this action")
            if not review.completed or not review.evaluable:
                self.log(db, "review_decision", "not_evaluable", catalogue=action, stage=stage,
                         authority=reviewer, evidence={"case_ref": case_ref, "critical_failure": review.critical_failure})
                if critical_ref is not None:
                    self._evaluate_demotion(db, action, stage, revision, critical_ref=critical_ref)
                return None
            try:
                db.execute("INSERT INTO stage_reviews (action,case_ref,stage,revision,agrees,critical,failure) "
                           "VALUES (?,?,?,?,?,?,?)",
                           (action, case_ref, stage, revision, agrees, critical, review.critical_failure))
            except sqlite3.IntegrityError as error:
                raise ControlError("Case already reviewed for this action") from error
            self.log(db, "review_decision", "approved" if review.reviewer_approved else "rejected",
                     catalogue=action, stage=stage, authority=reviewer,
                     evidence={"case_ref": case_ref, "agreement": agrees, "critical_disagreement": critical,
                               "critical_failure": review.critical_failure})
            self._evaluate_demotion(db, action, stage, revision, critical_ref=critical_ref)
            return agrees

    def promote(self, action, credential, *, expected_revision):
        with self.governed("stage_approval", action) as db:
            approver = self.authorise(credential, {"Chief Compliance Officer"})
            stage, revision = self.position(db, action)
            if self.control(db)[1] or self.halted() or revision != expected_revision:
                raise ControlError("Stale or stopped approval")
            if stage >= CEILINGS[action]:
                raise ControlError("Catalogue stage ceiling")
            window = self.rules["stage_promotion_cases"]
            cases, agreed, critical, failures = self.window(db, action, window, stage=stage, revision=revision)
            if (cases != window or agreed * 100 < self.rules["stage_min_agreement_percent"] * cases
                    or critical or failures):
                raise ControlError("A6 promotion evidence is insufficient")
            self._transition(db, action, Stage(stage + 1), revision, "a6_promotion",
                             {"cases": cases, "agreements": agreed, "critical_disagreements": critical}, approver)

    def lower_override(self, action, stage, credential, *, expected_revision):
        with self.governed("stage_override", action) as db:
            approver = self.authorise(credential, {"Chief Compliance Officer"})
            current, revision = self.position(db, action)
            if (type(stage) is not Stage or stage >= current or revision != expected_revision
                    or self.halted() or self.control(db)[1]):
                raise ControlError("Stale or invalid protective override")
            self._transition(db, action, stage, revision, "human_protective_override", {}, approver)

    def kill_switch(self, dry_run):
        if dry_run:
            return {"ok": True}
        with self.lifecycle:
            self.local_stop.set()
            marked = True
            try:
                with open(self.stop_marker, "a") as stream:
                    os.fsync(stream.fileno())
            except OSError:
                marked = False
            persisted, audited = self._persist_stop()
            if not persisted:
                raise ControlError("The stop is active but the database is unavailable" if marked
                                   else "The stop is active in this process only")
            if not audited:
                raise ControlError("The stop is active but audit is unavailable")
        return {"ok": True}

    def _persist_stop(self, attempts=3):
        """Return (persisted, audited). Never raises for a database failure."""
        for _ in range(attempts):
            audited = True
            try:
                with self.write() as db:
                    epoch, stopped = self.control(db)
                    if not stopped:
                        db.execute("UPDATE controls SET stopped=1,epoch=epoch+1 WHERE singleton=1")
                        db.execute("UPDATE action_stages SET stage=0,revision=revision+1")
                    # Persist the protective reset even if the audit sink cannot accept this event.
                    db.execute("SAVEPOINT kill_audit")
                    try:
                        self.log(db, "kill_switch", "already_stopped" if stopped else "all_shadow",
                                 stage=Stage.SHADOW, evidence={"epoch": epoch if stopped else epoch + 1})
                    except (sqlite3.Error, ValueError, TypeError, KeyError):
                        db.execute("ROLLBACK TO kill_audit")
                        audited = False
                    db.execute("RELEASE kill_audit")
                return True, audited
            except sqlite3.OperationalError:
                continue
        return False, False

    def recover(self, credential, *, expected_epoch):
        with self.lifecycle:
            with self.governed("control_recovery") as db:
                approver = self.authorise(credential, {"Chief Compliance Officer"})
                epoch, stopped = self.control(db)
                if epoch != expected_epoch or not stopped:
                    raise ControlError("Stale or invalid recovery")
                db.execute("UPDATE controls SET stopped=0,epoch=epoch+1 WHERE singleton=1")
                self.log(db, "control_recovery", "remains_shadow", stage=Stage.SHADOW,
                         evidence={"epoch": epoch + 1}, authority=approver)
                # If removal fails, the transaction rolls back and the stop remains.
                self.stop_marker.unlink(missing_ok=True)
            self.local_stop.clear()
