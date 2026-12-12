# Agent skeleton

The provided HTTP skeleton connects to the local simulator while keeping inference mocked. It requires Python 3.10 or later and uses the standard library. It verifies a case before using masked investigation tools. Unlinked account-history records provide limited handover context. Incident scoring remains gated until there is an authorised way to link the reported incident to a transaction.

| File | Responsibility |
| --- | --- |
| `agent.py`, `state.py` | Case orchestration, SQLite state, case-token binding and replay |
| `conversation.py`, `model.py`, `privacy.py`, `replies.py` | Local conversation features, validated mock output, allowlisted model inputs and reviewed replies |
| `budget.py` | Cumulative cost calculation and reservations. Phase 1 makes no billable requests. |
| `verification.py`, `gateway.py`, `investigation.py`, `risk.py` | Local handling of verification secrets, validated simulator reads, and A2/A8 scoring over synthetic normalised evidence |
| `policy_engine.py`, `policy/v1.yaml`, `governance.py` | Deterministic v1.0 policy, persistent stages and kill switch. Named review, approval and recovery are available only to isolated fixtures with an injected trusted authority. |
| `execution.py` | Fixture-only hold eligibility, limits and write lifecycle. It has no simulator dispatcher. |
| `<state db>.stop` | Written by the kill switch so a stop survives database failure and restart. Only named recovery removes it. |
| `audit.py`, `verify_chain.py`, `audit_checkpoint.py` | Global hash chain, JSONL export, standalone verifier and operator-sealed export snapshots |
| `service.py`, `tools.py` | Provided HTTP entry points and simulator wrappers. The Phase 1 suite uses fake tool implementations. |

Run the local suite from the project root.

```sh
PYTHONPATH=agent_skeleton .venv/bin/python -m unittest discover -s tests -v
```

With Docker and the provided simulator running, start the agent from the project root with `.venv/bin/python agent_skeleton/agent.py`. It reads the existing settings in `.env` and creates `agent_state.db`. Register the configured agent port on the simulator's Setup screen and run the connection check. The mock has no live inference transport. The gateway permits verification and masked reads only. The simulator creates staff tickets from the documented `handover` response. Interrupted turns are closed with one persisted handover request. The agent raises the ticket once through `escalate` with a stable `idempotency_key`, then returns the handover in the reply. A repeated request or a later turn on a closed case gets the same saved handover, with no other work. Delivery is recorded as confirmed (ticket ID returned), failed (rejected) or unconfirmed. See the [public interfaces](../docs/interfaces.md) for the simulator contract.

The mock process does not provision a budget ledger. Paid reservations are disabled without a reconciled ledger and the current receipt from an independent operator record. A missing, damaged or rolled-back ledger must be reconciled. Preserve the same ledger and current receipt across agent changes, restarts and recovery.

### Audit export verification

Run the published command on the complete, ordered JSONL export.

```sh
.venv/bin/python agent_skeleton/verify_chain.py FULL_EXPORT.jsonl
```

An operator with a private key file of at least 32 bytes can enrol a new lineage from an empty global export. Keep the key, its companion `.audit-seals` file, the trusted checkpoint, and the current receipt outside the agent's writable storage. To advance the lineage, use the latest checkpoint and independently held receipt. The new export must retain the complete previously sealed prefix. Each receipt verifies the exact snapshot the operator signed. A missing or inconsistent lineage requires independent reconciliation before signing resumes.

```sh
.venv/bin/python agent_skeleton/audit_checkpoint.py seal EMPTY_EXPORT.jsonl GENESIS_CHECKPOINT OPERATOR_KEY --initial
.venv/bin/python agent_skeleton/audit_checkpoint.py seal FULL_EXPORT.jsonl CHECKPOINT OPERATOR_KEY --previous-checkpoint PRIOR_CHECKPOINT --previous-receipt PRIOR_RECEIPT
.venv/bin/python agent_skeleton/audit_checkpoint.py verify FULL_EXPORT.jsonl CHECKPOINT OPERATOR_KEY CURRENT_RECEIPT
.venv/bin/python agent_skeleton/audit_checkpoint.py verify-case FULL_EXPORT.jsonl CHECKPOINT OPERATOR_KEY CURRENT_RECEIPT CASE_EXPORT.jsonl CASE_ID
```

Case-filtered exports preserve the original global link fields and are checked as a projection of the sealed full export. The Audit Viewer reports the runtime chain check. The operator check also detects a validly rehashed copy or a truncated tail relative to the sealed snapshot.
