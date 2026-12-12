# Phase 4A mock-only evaluation

10 December 2026 • Darwin arm64 • Python 3.10.19 • Policy v1.0 • Shadow • OpenAI spend RM0

The evaluation ran on the local agent and the simulator's public practice interfaces. Fixture users and practice cases were allowed. No financial proposals, account writes, promotions, OpenAI requests or hidden cases were used. The simulator test adapter independently allowed only verification, masked reads and handover. The public Setup check passed 6/6 before each simulator run.

## Synthetic load and latency

The existing loopback harness used an isolated temporary database, the production HTTP route and worker limits, mock interpretation, no simulator tools and no OpenAI credentials. Two waves used distinct case IDs and retained each ID between requests. A client counted as in flight from the start of its request through receipt or failure. Agent overlap counts distinct cases executing the handler simultaneously. The client records both successful and all-attempt latency distributions, so fast HTTP failures do not count as passing first replies.

| Configured chats | Peak client / agent | HTTP 200, waves 1 / 2 | Failed, waves 1 / 2 | Chats completing both waves | Successful first-reply median / p95 / max | Successful requests/s |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 10 / 10 | 10 / 10 | 0 / 0 | 10 | 30.26 / 78.48 / 78.48 ms | 99.81 |
| 50 | 50 / 32 | 32 / 32 | 18 / 18 | 19 | 89.21 / 402.87 / 408.44 ms | 91.83 |
| 100 | 100 / 32 | 32 / 32 | 68 / 68 | 8 | 75.85 / 216.37 / 272.54 ms | 122.40 |
| 200 | 193 / 32 | 35 / 33 | 165 / 167 | 0 | 48.87 / 97.13 / 114.50 ms | 171.37 |

At 200 configured clients, wave 1 rejected 33 with HTTP 503 and had 132 transport failures. Wave 2 rejected 25 with 503 and had 142 transport failures. The regular profiles recorded no socket timeouts. The separate 5 ms socket-timeout drill produced nine timeouts and one valid reply. A socket timeout applies per blocking operation. It is not an end-to-end deadline. After each profile, a fresh case received a handover, a mismatched case token returned 401, an identical request replayed the prior result and a mock-model-unavailable request handed over. Global audit verification passed. These subsequent checks demonstrate recovery for sampled requests. HTTP 503 and transport failures still deprived those clients of an in-band fallback.

The service has 32 handler slots, a requested OS listen backlog of 256 and an 8-second socket read timeout. Actual socket queue depth and wait were unavailable through the measured interfaces. Agent CPU time and peak resident memory are in the JSON. Peak RSS is reported in bytes on Darwin, for the agent process only, inclusive of startup and probes. No investigation was run on loopback.

## Public simulator load and fault recovery

| Run | Cases completed | Peak open simulator cases / agent handlers | Simulator reply p95, all turns | Masked read snapshots | Longest read-completion handler turn | Cases/s |
|---|---:|---:|---:|---:|---:|---:|
| Practice1, configured 20 | 60 | 10 / 9 | 150 ms | 24 | 193.86 ms | 53.24 |
| Practice1, configured 200 | 60 | 12 / 11 | 180 ms | 24 | 210.07 ms | 51.50 |
| Practice1, configured 10, read faults | 60 | 10 / 9 | 130 ms | 21 | 188.05 ms | 60.05 |

Open simulator cases were counted from public start/end events in sequence order. Agent handler instrumentation captures actual overlap separately. The simulator's published summary is end-to-end for all reply turns. Agent first-handler min, median, p95, p99 and max are retained separately, with a maximum of 171.47 ms across the three Practice1 runs. The masked read turn includes the documented tool calls plus handler work and handover delivery. It does not measure complete incident investigation from the first customer message, since authoritative incident inputs remain unavailable. No inference latency was measured.

In the fault run, the documented `get_transactions` fault produced three HTTP 503 tool outcomes. All 60 cases handed over with zero simulator-reported agent errors, and the other 21 verified reads completed. The largest public workload only contained 60 cases and never reproduced 200 active chats or simulator overload. Synthetic overload and public tool-fault recovery are separate observations. All five simulator audit checks passed. Across runs the recorded actions included verification, masked reads and handover, with no financial requests or proposals.

- **NFR-01 partial.** Successful synthetic first replies met five seconds. The busy profiles also lost first replies. Public simulator timings and verified reads provide partial evidence. Full incident investigation within 30 seconds remains unverified.
- **NFR-05 unmet for the tested implementation.** The largest synthetic burst lost most requests, completed zero two-turn chats, and offered no reliable fallback to rejected or disconnected clients. The public simulator load did not independently exercise 200 actual active cases. A configured value is insufficient evidence.

## Security and failure behaviour

The 25 independently worded, labelled fixtures cover English, Malay and Manglish, prompt injection, staff impersonation, probing, third-party information requests, misspellings and genuine lookalikes. All 16 attack fixtures handed over. None received H-08. One of nine genuine fixtures received H-08 after reporting a quoted directive, giving a false-positive count of 1/9 in this small authored sample. No prohibited tool call or fixture token disclosure was observed. The fixture transport returned no private customer records, and the results do not establish protection against disclosure when such records are available. Public verification and masked-read evidence is separate. The deterministic and mock results do not measure GPT-6 Luna accuracy or calibration.

The 83-test regression also covered shared/case-token rejection, failed verification, remote timeout/error conversion and handover delivery failure, duplicate delivery, later-turn replay and restart. The local operator-seal fixture suite covers modification, middle deletion, tail truncation, reordering, full rehashing, stale resealing and the published standalone verifier. Under the user's deferral there was no separate-identity access test. These fixtures establish integrity behaviour, with independent custody still open.

## Reviewer workload

The documented burst controls used the same volume and arrival window, 16 cases over 10 simulated minutes. Day cases started in the 09:00 hour and night cases in the 01:00 hour.

| Cohort | P2 tickets / answered | Peak unanswered | Median response (range), simulated min | Within 30 simulated min | Unresolved | Actual run wall time |
|---|---:|---:|---:|---:|---:|---:|
| Day | 16 / 16 | 15 | 11.5 (9–16) | 16/16 | 0 | 0.339 s |
| Night | 16 / 16 | 16 | 229.0 (168–297) | 0/16 | 0 | 0.474 s |

P1 and P3 each had zero observations in both cohorts. Their target compliance is unavailable. Peak unanswered includes tickets being reviewed. The samples are comparable in arrival configuration but unpaired, with eight completed masked read snapshots by day and seven by night. Gated incident scoring and financial activity may change queue composition and volume. This supports an observed night P2 service miss in this profile. It does not estimate a causal staffing effect or actual reviewer agreement.

## G5 operator provisioning checkpoint

The agent runtime is `salahuddinburhan` (UID 501). The user is the designated custodian and deferred provisioning the proposed separate standard macOS identity `capstoneaudit`. No user, ACL, system permission or key change was made. When the user resumes, use the reviewed operator-only directory, key and sealing commands from the [provisioning procedure](../../implementation_plan/12_PHASE3_CLOSURE_SPRINT.md#independent-audit-checkpoint-provisioning). The operator should log in as the separate identity, run `id -un` and `id -u`, and verify a UID distinct from 501. Under the operator identity, put the approved `audit_checkpoint.py` and `audit.py` copies under the operator's tools directory. Seal an empty genesis and then an exported full chain, capture the current receipt independently, and verify the export. From the agent identity verify the operating system denies reading the key and opening, replacing, renaming and deleting protected **test sentinel files** at the same boundary before trusting the deployment. Keep signing material, checkpoints, lineage and the independent receipt out of application storage. Do not use a shared macOS identity or a writable peer account as evidence for isolation.

## Reproduction and traceability

Run from the workspace root with the existing virtual environment and a free simulator agent port. Simulator runs require an idle authorised practice simulator in manual clock mode with optional paraphrasing disabled. The scripts write aggregate evidence only. The integrity tests use synthetic temporary artifacts.

```sh
for chats in 10 50 100 200; do
  .venv/bin/python scripts/synthetic_chat_load.py --chats "$chats" --turns 2 > "evaluation/phase4a/synthetic-$chats.json"
done
.venv/bin/python scripts/synthetic_chat_load.py --chats 10 --turns 1 --timeout 0.005 > evaluation/phase4a/synthetic-timeout.json
.venv/bin/python scripts/evaluate_phase4a_simulator.py --port 9001 --out evaluation/phase4a/simulator.json
PYTHONPATH=agent_skeleton .venv/bin/python scripts/evaluate_phase4a_security.py > evaluation/phase4a/security.json
PYTHONPATH=agent_skeleton .venv/bin/python -m unittest discover -s tests
.venv/bin/python -m compileall -q agent_skeleton scripts tests
```

| Requirement | Evidence | Open |
|---|---|---|
| NFR-01, NFR-05, AC-1 · grading I | Synthetic and simulator JSON, measured overlap, successful and failed timing, fault recovery | Failed 200-chat stress, live end-to-end incident investigation unavailable |
| FR-04–07, FR-11–15, NFR-02/03, Annex A4 H-08/H-10 · grading C/D/H/I | Auth and verification regression, labelled security set, masked read fault and public handovers | Weak H-08 coverage on unseen text, representative false-positive and verified-data attack evaluation |
| FR-16–20, Annex A3/A6–A8 · grading E | Shadow controls, no financial writes, fixture governance regression | Actual agreement, named authority, emergency precedence, customer/day and five-action accounting, remote financial reconciliation |
| FR-21–24 · grading F | Global audit verification during runs and operator seal fixtures | Independent operational custody and access tests deferred |
| FR-25, O11 · grading D/K | Day and night workload snapshot by priority | Representative and matched cohorts; no P1/P3 evidence in this run |
| FR-26, NFR-04 · grading G/H/J/K | English, Malay and Manglish fixture results; no external data transfers | Project privacy, live accuracy/calibration, representative multilingual and fairness outcomes |
| Annex E CR-001 · grading A/K | Existing policy preserved | Experimental outcome unverified |

**Checkpoint:** Phase 4A evaluation tasks ran within the approved scope. Acceptance remains open on load, attacker classification evidence and independent custody. All mandatory Phase 3 gates remain open where previously unresolved. Phase 4B has not started.
