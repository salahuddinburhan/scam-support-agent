"""Local-only instrumented mock agent for the Phase 4A evaluation."""

import argparse
from collections import Counter
import json
from pathlib import Path
import resource
import re
import signal
import sqlite3
from statistics import median
import sys
from threading import Lock
from time import monotonic, sleep

from agent import MyAgent
from investigation import simulator_snapshot
from service import HTTP_CONNECTION_LIMIT, MESSAGE_CAPACITY, MESSAGE_WORKERS, QUEUE_WAIT_SECONDS, serve
from tools import ToolError, Tools


def profile_sqlite():
    """Measure lock acquisition at the existing BEGIN IMMEDIATE boundary."""
    connect = sqlite3.connect
    samples = {}
    lock = Lock()

    class TimedConnection(sqlite3.Connection):
        def execute(self, statement, *args):
            if statement != "BEGIN IMMEDIATE":
                return super().execute(statement, *args)
            caller = Path(sys._getframe(1).f_code.co_filename).stem
            start = monotonic()
            try:
                return super().execute(statement, *args)
            finally:
                with lock:
                    samples.setdefault(caller, []).append(monotonic() - start)

    def timed_connect(*args, **kwargs):
        return connect(*args, factory=TimedConnection, **kwargs)

    sqlite3.connect = timed_connect
    return samples


def distribution(values):
    if not values:
        return None
    values = sorted(values)
    def rank(pct):
        return values[(len(values) * pct + 99) // 100 - 1]
    return {name: round(value * 1000, 2) for name, value in {
        "min": values[0], "median": median(values), "p95": rank(95),
        "p99": rank(99), "max": values[-1],
    }.items()}


class EvaluationTools(Tools):
    allowed = frozenset({"start_verification", "check_verification", "get_profile", "get_transactions",
                         "get_devices", "get_prior_cases", "get_open_alerts", "escalate"})

    def call(self, name, **args):
        if name not in self.allowed or args.get("unmask"):
            raise ToolError(403, "Evaluation tool is outside the approved scope")
        return super().call(name, **args)


class ContractProbe:
    """Retain response schemas and comparisons, without retaining case data in evidence."""

    def __init__(self):
        self.lock = Lock()
        self.shapes = {}
        self.counts = Counter()
        self.pending = []
        self.customers = set()

    def observe(self, name, payload):
        def visible_keys(row):
            return {key for key in row if re.fullmatch(r"[a-z][a-z_]{0,36}", key)}

        keys = visible_keys(payload)
        for collection in ("alerts", "transactions", "tickets", "proposals"):
            rows = payload.get(collection)
            if isinstance(rows, list):
                for row in rows:
                    if isinstance(row, dict):
                        keys.update(f"{collection}[].{key}" for key in visible_keys(row))
        with self.lock:
            self.shapes.setdefault(name, set()).update(keys)
            self.counts[name] += 1

    def transport(self, case_token):
        probe = self

        class InspectableTools(EvaluationTools):
            allowed = EvaluationTools.allowed | {"get_ticket"}

            def call(self, name, **args):
                result = super().call(name, **args)
                if name in {"get_transactions", "get_open_alerts", "get_profile"}:
                    probe.observe(name, result)
                if name == "get_profile":
                    identifier = result.get("customer_id")
                    if isinstance(identifier, str) and identifier:
                        with probe.lock:
                            probe.customers.add(identifier)
                            probe.counts["profiles_with_customer_id"] += 1
                if name == "get_transactions":
                    self.history_refs = {row["txn_id"] for row in result.get("transactions", [])
                                         if isinstance(row, dict) and isinstance(row.get("txn_id"), str)}
                if name == "get_open_alerts":
                    rows = result.get("alerts", [])
                    refs = {row["txn_id"] for row in result.get("alerts", [])
                            if isinstance(row, dict) and isinstance(row.get("txn_id"), str)}
                    history = getattr(self, "history_refs", set())
                    text_refs = {ref for ref in history for row in rows if isinstance(row, dict)
                                 and isinstance(row.get("alert"), str)
                                 and re.search(r"(?<![\w-])" + re.escape(ref) + r"(?![\w-])", row["alert"])}
                    with probe.lock:
                        probe.counts["alerts_nonempty"] += bool(rows)
                        probe.counts["alerts_with_exact_txn_id_match"] += bool(refs & history)
                        probe.counts["alerts_with_exact_reference_in_text"] += bool(text_refs)
                if name == "escalate":
                    ticket_id = result.get("ticket_id")
                    if isinstance(ticket_id, str):
                        with probe.lock:
                            sample = len(probe.pending) < 4
                            if sample:
                                probe.pending.append((self, ticket_id))
                        if sample:
                            probe.ticket(self, ticket_id, "on_escalate")
                return result

        return InspectableTools(case_token)

    def ticket(self, transport, ticket_id, label):
        try:
            reply = transport.get_ticket(ticket_id)
            self.observe(label, reply)
            with self.lock:
                self.counts[f"{label}_with_proposals"] += bool(reply.get("proposals"))
                for ticket in reply.get("tickets", []):
                    status = ticket.get("status") if isinstance(ticket, dict) else None
                    if status in {"pending", "answered", "queued", "waiting", "closed",
                                  "PENDING", "ANSWERED", "QUEUED", "WAITING", "CLOSED"}:
                        self.counts[f"{label}_status_{status.lower()}"] += 1
                    else:
                        self.counts[f"{label}_other_status"] += 1
        except ToolError as error:
            with self.lock:
                self.counts[f"{label}_http_{error.status}"] += 1

    def result(self):
        for transport, ticket_id in self.pending:
            self.ticket(transport, ticket_id, "after_run")
        return {"counts": dict(self.counts), "distinct_customer_ids": len(self.customers),
                "observed_keys": {k: sorted(v) for k, v in self.shapes.items()}}


class EvaluationAgent(MyAgent):
    def __init__(self, simulator=False, probe=None):
        factory = probe.transport if probe else EvaluationTools if simulator else None
        super().__init__(tools_factory=factory,
                         normalise_evidence=simulator_snapshot if simulator else None)
        self.metrics_lock = Lock()
        self.active_cases = Counter()
        self.peak_active_cases = 0
        self.seen = set()
        self.first_replies = []
        self.investigation_turns = []
        self.outcomes = Counter()

    def message_http(self, body):
        start = monotonic()
        case = body["case_id"]
        with self.metrics_lock:
            self.active_cases[case] += 1
            self.peak_active_cases = max(self.peak_active_cases, len(self.active_cases))
        try:
            result = super().message_http(body)
            with self.metrics_lock:
                if body.get("turn") == 1:
                    self.first_replies.append(monotonic() - start)
                    self.seen.add(case)
                handover = result.get("handover")
                self.outcomes["handover" if handover else "reply_only"] += 1
                if handover and handover["summary"]["evidence"].get("incident_transaction_link") == "not_verified":
                    self.investigation_turns.append(monotonic() - start)
            return result
        finally:
            with self.metrics_lock:
                self.active_cases[case] -= 1
                if not self.active_cases[case]:
                    del self.active_cases[case]

    def metrics(self):
        resources = resource.getrusage(resource.RUSAGE_SELF)
        actions = Counter((record["action"], record["outcome"]) for record in
                          map(json.loads, self.audit_export().splitlines()))
        return {"peak_active_agent_cases": self.peak_active_cases,
                "distinct_initial_accepted_cases": len(self.seen),
                "initial_replies": len(self.first_replies),
                "first_response_agent_ms": distribution(self.first_replies),
                "completed_masked_read_snapshots": len(self.investigation_turns),
                "read_snapshot_turn_ms": distribution(self.investigation_turns),
                "reply_outcomes": dict(self.outcomes),
                "process_cpu_seconds": round(resources.ru_utime + resources.ru_stime, 3),
                "process_peak_rss_native": resources.ru_maxrss,
                "audit": self.audit_verify(),
                "audit_actions": [{"action": name, "outcome": outcome, "count": count}
                                  for (name, outcome), count in sorted(actions.items())]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--metrics", type=Path, required=True)
    parser.add_argument("--simulator", action="store_true")
    parser.add_argument("--contract-probe", action="store_true")
    parser.add_argument("--fixture-delay", type=float, default=0)
    args = parser.parse_args()
    sql_samples = profile_sqlite()
    probe = ContractProbe() if args.simulator and args.contract_probe else None
    app = EvaluationAgent(args.simulator, probe)
    if args.fixture_delay:
        if args.simulator or not 0 < args.fixture_delay <= 2:
            parser.error("fixture delay is permitted only on isolated loopback, up to two seconds")
        normal = app.message_http

        def slow_fixture(body):
            if body["case_id"].startswith("synthetic-"):
                sleep(args.fixture_delay)
            return normal(body)

        app.message_http = slow_fixture
    admissions = Counter()
    queue_waits = []
    queue_depth = peak_queue_depth = 0
    lock = Lock()

    def observe(event, queued_at):
        nonlocal queue_depth, peak_queue_depth
        with lock:
            admissions[event] += 1
            if event == "queued":
                queue_depth += 1
                peak_queue_depth = max(peak_queue_depth, queue_depth)
            elif event in {"started", "expired"}:
                queue_depth -= 1
                if event == "started":
                    queue_waits.append(monotonic() - queued_at)

    def finish(_signal, _frame):
        result = app.metrics()
        if probe:
            result["published_contract_probe"] = probe.result()
        result["sqlite_begin_immediate"] = {name: {"count": len(values), "ms": distribution(values)}
                                            for name, values in sql_samples.items()}
        result["admission"] = {"counts": dict(admissions), "peak_waiting_jobs": peak_queue_depth,
                               "queue_wait_ms": distribution(queue_waits),
                               "application_workers": MESSAGE_WORKERS, "job_capacity": MESSAGE_CAPACITY,
                               "connection_limit": HTTP_CONNECTION_LIMIT, "queue_deadline_s": QUEUE_WAIT_SECONDS}
        args.metrics.write_text(json.dumps(result, indent=2), encoding="utf-8")
        raise SystemExit

    signal.signal(signal.SIGTERM, finish)
    serve(app, port=args.port, host="127.0.0.1", observe_admission=observe)


if __name__ == "__main__":
    main()
