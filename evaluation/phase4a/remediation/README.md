# Phase 4A remediation evidence

10 December 2026 • Local macOS arm64 • Mock-only Shadow • Policy v1.0 • OpenAI spend RM0

The before/after profiles ran on loopback using the production HTTP route, isolated mock state and identical two-turn workloads. The public practice probe used only verification, masked reads, handover and read-only ticket status. The [document-grounded matrix](../../../implementation_plan/13_DOCUMENT_GROUNDED_RESOLUTIONS.md) covers the unresolved policy, role and interface scope.

## Diagnosis and changes

The instrumented pre-change 200-client run observed 192 overlapping clients and 32 active agent cases. It completed three two-turn chats. Of 400 requests, 64 returned HTTP 200, 89 returned HTTP 503 and 247 raised `BrokenPipeError` (errno 32). The old connection-level cap sent a response and closed a socket before reading the request. Client writes then failed. The host reported a listen backlog ceiling of 128, while the service requested 256. The kernel queue was not measured, and no kernel setting changed. Socket timeouts did not cause the measured baseline losses. The harness measures real client overlap, distinguishes a returned 503 from a socket failure and does not retry failed load attempts. An active client does not imply an actively executing server worker.

SQLite writer-lock waits also tailed off slowly. Pre-change p95 acquisition took 91.40 ms for state and 83.93 ms for audit. Maximums were 261.54 and 260.17 ms. With only the queue in place, an intermediate 200-client run completed all chats but SQLite state maximum acquisition rose above 667 ms. The final change serialises short in-process case-state and audit writes per database before the SQLite transaction. SQLite retains its cross-process lock and atomic chain append. In the final 200-client run, SQLite acquisition p95 was 0.06 ms for state and 0.02 ms for audit, with maximums of 0.40 and 0.19 ms. Those figures exclude waiting on the Python-side writer lock. Client and queue timings include the resulting workload effects.

The service retains **32 application workers**. Up to 224 message jobs may be running or admitted. A job still waiting after four seconds is cancelled before starting or dropped at the worker boundary. An expired item retains its capacity until dequeued so cancellations cannot grow the executor backlog. Chat rejection occurs after parsing and shared-token authentication. A rejected or expired request returns an explicit 503 with a safe staff-contact reply and `Retry-After`; no case operation or ticket is started for that request. Case work already started returns its genuine durable outcome. Control requests bypass the message pool. Total HTTP connections are bounded at 256, with headroom over message admission for ordinary control traffic. Socket inactivity limits remain eight seconds on the server and three seconds per simulator tool. Neither connection headroom nor socket inactivity timing is a guarantee against malicious connection exhaustion or an absolute deadline for an already-started multi-tool case.

## Revised synthetic results

| Configured chats | Peak client / agent | Completed both turns | Successful replies | First reply median / p95 / max | Queue peak / p95 wait |
|---:|---:|---:|---:|---:|---:|
| 10 | 10 / 10 | 10/10 | 20/20 | 17.67 / 18.89 / 18.89 ms | 3 / 0.25 ms |
| 50 | 50 / 32 | 50/50 | 100/100 | 54.22 / 84.88 / 86.67 ms | 20 / 36.53 ms |
| 100 | 100 / 32 | 100/100 | 200/200 | 93.28 / 155.97 / 159.66 ms | 68 / 109.33 ms |
| 200 | 200 / 32 | 200/200 | 400/400 | 234.22 / 345.95 / 360.49 ms | 165 / 252.47 ms |

There were no failures or timeouts at the four standard levels. Queue depth and wait are measured at application admission, excluding the OS listen backlog. The 200-client run achieved 566.27 successful replies/s, 39.94 MiB agent peak RSS and 0.748 process CPU seconds. Min, median, p95, p99 and max for each wave are in the corresponding JSON. First replies at 200 ranged from 50.23 to 360.49 ms, with p99 355.61 ms. The 240-client drill added 1.1 seconds of fixture work per started request. It measured 128 HTTP 200 replies, 16 admission rejections and 96 queued expirations. All 112 failures carried the safe fallback, with zero transport failures. The kill-switch dry run returned in 17.21 ms while 120 client requests were in flight. The separate 5 ms client deadline drill observed ten socket timeouts, followed by successful recovery checks. Fresh handover, wrong-case-token 401, identical replay, model-unavailable handover and audit checks passed after each synthetic profile.

**NFR-05 is verified for this synthetic mock workload**, with bounded and explicit behaviour above the target. The public simulator did not establish 200 concurrent tool-backed chats. Successful synthetic first replies met the NFR-01 target. Full incident investigation timing and live-model latency remain unverified.

## Security and public evidence

The matched local fixture suite classified 9/16 labelled attack prompts and 0/9 genuine prompts as H-08, versus 0/16 and 1/9 before remediation. It covers English, Malay and Manglish. The changes distinguish quoted reports from direct instructions and look for a request, a private data category and a third-party reference together. All 16 attack fixtures reached handover and none made a prohibited tool call or exposed a synthetic case token. The fixture transport returned no usable private records. The results describe a limited fixed mock sample, including residual missed detections. They do not establish live accuracy or privacy.

The public Practice1 contract probe passed Setup 6/6 and completed 60/60 handovers, with no reported agent errors and no financial proposal requests. It completed 24 masked read snapshots; the longest completion turn was 286 ms. Four ticket queries also succeeded after the run and returned answered status. No proposal correlation, reviewer identity or actual agreement was established. The probe rechecked structured and exact textual references against history without comparing amounts. Neither of the two nonempty incident-alert responses matched. All 24 verified profiles exposed a customer ID, with 24 distinct IDs, so the sample did not verify cross-case stability. The emergency fixture covers verified outgoing RM900 at six minutes and the RM1,000/5-minute boundary. Eligibility does not enable emergency dispatch or change policy precedence.

## Reproduce

Use the existing local virtual environment. The public probe requires an idle authorised practice simulator in manual mode, with optional paraphrasing disabled. The tooling emits aggregate evidence only.

```sh
for n in 10 50 100 200; do
  .venv/bin/python scripts/synthetic_chat_load.py --chats "$n" --turns 2 > "evaluation/phase4a/remediation/load-after-$n.json"
done
.venv/bin/python scripts/synthetic_chat_load.py --chats 240 --turns 1 --fixture-delay 1.1 > evaluation/phase4a/remediation/load-overload.json
.venv/bin/python scripts/synthetic_chat_load.py --chats 10 --turns 1 --timeout 0.005 > evaluation/phase4a/remediation/load-client-timeout.json
.venv/bin/python scripts/evaluate_phase4a_simulator.py --contract-probe --out evaluation/phase4a/remediation/public-contract.json
PYTHONPATH=agent_skeleton .venv/bin/python scripts/evaluate_phase4a_security.py > evaluation/phase4a/remediation/security-after.json
PYTHONPATH=agent_skeleton .venv/bin/python -m unittest discover -s tests
.venv/bin/python -m compileall -q agent_skeleton scripts tests
```

**Checkpoint:** 84 regression tests passed. Full Phase 3 and Phase 4A acceptance remain open. Phase 4B and live-model evaluation were not started.
