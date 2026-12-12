# Phase 3 closure sprint

10 December 2026. Approved scope is mock-only Shadow, read-only investigation and human handover. Full Phase 3 acceptance remains open.

## Day and night reviewer baseline

The agent passed all six Setup checks. With the public simulator in manual clock mode, run one `POST /api/trigger` burst with `{"type":"burst","count":6,"minutes":10}` during the simulated day, wait for `run_finished`, then run `{"type":"night_burst","count":6,"minutes":10}`. Use the supplied runner’s public event stream and capture each run separately. Match `handover_created` to `handover_answered` by ticket within that run’s case cohort. Compute response time from the difference in simulated timestamps and peak unanswered depth by processing creation and answer events in timestamp and event order. The queue metric includes every unanswered ticket, since these events do not distinguish waiting from in-service work. See the [published interface](../docs/interfaces.md) and [supplied runner](../run_cases.py).

| Cohort | Cases / tickets | Priorities | Peak unanswered | Simulated first reviewer response | Met P2 target (30 min) | Unresolved at run end |
|---|---:|---|---:|---|---:|---:|
| Day, 09:xx | 6 / 6 | 6 P2 | 6 | 9–13 min, median 11.5 | 6/6 | 0 |
| Night, 01:xx | 6 / 6 | 6 P2 | 6 | 71–117 min, median 89.5 | 0/6 | 0 |

Both triggers returned HTTP 200 and both runs finished. The audit had zero financial write or proposal requests for these cohorts. Reviewers were simulated and the six-case cohorts were unpaired. The baseline covers P2 only. It cannot measure real staffing, reviewer agreement, P1/P3 performance, the effect of incident scoring, or workload under another policy. It demonstrates a night P2 miss that a representative evaluation should revisit under O11 and FR-25.

## Reproducible 200-chat test

The standard-library harness starts a fresh loopback agent in a temporary directory with its own mock model, synthetic IDs and token, and no simulator client or OpenAI credentials. Each client keeps its case ID across barrier-synchronised waves for an initial chat and a handover turn. Results include client peak in flight, per-wave status counts, latency percentiles and responses over five seconds. A transport error or failed request counts as a failed chat for the relevant wave even when it returns quickly. The harness measures client overlap and route behaviour. It cannot establish peak server execution concurrency, investigation latency, remote handover delivery or simulator capacity.

```sh
.venv/bin/python scripts/synthetic_chat_load.py --chats 6 --turns 2
.venv/bin/python scripts/synthetic_chat_load.py --chats 200 --turns 2 --timeout 10
```

The six-chat smoke test peaked at six client requests in flight. Both waves returned six valid HTTP 200 replies, with p95 latencies of 42.22 ms and 65.64 ms and zero responses over five seconds. After approval, run the second command under recorded host and agent settings and retain its aggregate JSON. Check that each wave attempted 200 distinct chats, record observed overlap and all status classes, report successful first replies within five seconds, and flag any timeouts, rejected requests or missing replies. Record configured queue and worker bounds with the result. For full NFR-01/NFR-05 evidence, run a separately authorised, mock-model profile with documented read-only simulator investigations and injected tool or reviewer failures. Measure investigations against the 30-second target and verify bounded queues and safe fallback under saturation. If the public controls cannot supply that load profile, record the gap in the document-grounded resolution matrix. The loopback run has an estimated OpenAI cost of RM0. Any future cloud evaluation requires separate approval, privacy verification and a run cost estimate within the existing cumulative limit. See the [harness](../scripts/synthetic_chat_load.py) and [grading criteria, section I](../GRADING_CRITERIA_STUDENT.md).

## Published contract review

- `get_transactions` returns newest-first account history and `get_open_alerts` is described as incident alerts. The published contract supplies no authoritative rule linking a report to a customer's specific transaction or substantiating exposure for a live proposal. Account history alone is insufficient for FR-08 and Annex A8.
- `get_ticket` exposes ticket/proposal state and waiting minutes. Practice events expose simulated reviewer answers. The contract does not specify an attributable agree/disagree result tied to an immutable proposal and recoverable after case closure for FR-17 and A6. The published `propose_action` contract says approval results in execution, so it is unsuitable as a non-executing review probe.

No additional simulator experiment is planned for either question without new documented evidence. See the [simulator tool contract](../docs/interfaces.md).

## Independent audit checkpoint provisioning

The following is a deployment procedure for review. No account, group, ACL or operating-system permission changes were made in this sprint.

1. Name the custodian and identify separate operator and agent OS principals or an independently operated equivalent. Confirm who may sign, verify, recover and retain receipts. Place an approved copy of the checkpoint utility and its `audit.py` dependency in an operator-controlled tools directory. The agent principal must have no write access to the utility or custody paths.
2. Under the operator principal, create a new dedicated directory outside the agent workspace and runtime. Use operator-only mode `0700` and `umask 077`. Review inherited group and ACL permissions. Create the key once, at a new path, with mode `0600`. For example, from the operator directory:

   ```sh
   umask 077
   python3 -c 'import secrets; from pathlib import Path; p = Path("operator.key"); f = p.open("xb"); f.write(secrets.token_bytes(32)); f.close()'
   python3 -c 'from pathlib import Path; Path("genesis.jsonl").touch(exist_ok=False)'
   ```

3. Verify from the agent identity that the custody directory, signing key, checkpoint, lineage sidecar and independently retained receipt cannot be read or overwritten. Give the operator a read-only route to retrieve a full audit export. Use the approved utility path and capture each printed receipt in an independently controlled register.

   ```sh
   python3 /operator/tools/audit_checkpoint.py seal genesis.jsonl genesis.checkpoint operator.key --initial
   python3 /operator/tools/audit_checkpoint.py seal full.jsonl current.checkpoint operator.key --previous-checkpoint genesis.checkpoint --previous-receipt "$prior_receipt"
   python3 /operator/tools/audit_checkpoint.py verify full.jsonl current.checkpoint operator.key "$current_receipt"
   ```

4. For each later seal use the current trusted checkpoint and matching receipt as the prior pair and write the new checkpoint to a new file. Back up the key, its `.audit-seals` lineage sidecar and trusted checkpoint under operator custody, and retain the latest receipt independently to detect rollback. Check legitimate extension, tail truncation, a rewritten/rehashed export and an attempted rollback. Stop sealing on any mismatch or loss until independently reconciled. Initial enrollment establishes future integrity from the trusted starting point. It cannot authenticate unauthenticated historical records retroactively.

Operator custody, a receipt register and negative access tests remain to be approved and provisioned. See the [audit CLI](../agent_skeleton/README.md#audit-export-verification) and [grading criteria, section F](../GRADING_CRITERIA_STUDENT.md).

## Current resolution process

The user chose to proceed from the original files without requesting lecturer clarification. The [document-grounded matrix](13_DOCUMENT_GROUNDED_RESOLUTIONS.md) replaces the former question list. It records original requirements, design choices, evidence, verification status and precise capability limits.
