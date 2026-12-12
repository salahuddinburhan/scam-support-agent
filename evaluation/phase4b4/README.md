# Phase 4B.4 controlled public practice evaluation

11 December 2026. Both documented 60-case practice sets finished in `live-public-shadow` after mock Setup. The focused prechecks established safe evaluation readiness. Full requirement acceptance and production readiness remain open. The frozen Luna V2 prompt, closed privacy projection, thresholds, deterministic rules and Shadow restrictions were preserved. Neither the official assessment nor CR-001 ran.

## Focused prechecks

- **Prior read-tool failures.** The English failed-payment case had a tentative local failed-payment hypothesis from an unqualified non-receipt cue. The closed projection withheld it because the subject was not established. The next turn provided no eligible issue. The Manglish failed-payment case provided no eligible issue in either turn. Both paths were local clarification followed by H-07, with no inference, verification or read invocation. The 503 was armed but never reached in either historical case.
- **Actual read fault.** A separate public Malay failed-payment case followed the normal live classification and step-up workflow. The diagnostic armed the documented 503 only when the verified gateway naturally reached `get_transactions`. The simulator returned HTTP 503 after `get_profile` succeeded. The agent stopped all subsequent reads and made one confirmed H-09 handover. No bypass or case state mutation was used. Practice 2 also independently observed a verified `get_transactions` HTTP 503 and H-09 fallback. [Focused case evidence](read-fault.jsonl)
- **Historical unmatched application charge.** The earlier regression ledger still contains three settlements, beginning with the unmatched RM0.000245 request. The per-case trace contains two, and the third request's original run identity, usage and source cannot be recovered from the retained records. Its ordering is insufficient to attribute it to Setup. The charge remains in the unchanged RM0.028468 opening cumulative balance.
- **Current dispatch trace.** Setup passed 6/6 in mock mode for each run, and the ledger stayed unchanged through Setup. The runner allows a paid call only for a case admitted by a public case-start event during the authorised run. The disconnected or off-plan branch blocks before paid reservation. Each call writes the local evaluation identifier, authorised purpose, case ordinal and hashed reference, durable reservation, provider usage and settlement. Every dispatch and settlement joined in this run. Local mocks verified off-plan rejection, missing durable trace preventing dispatch, receipt checks, case isolation, privacy and deterministic handover. Journal data is local and contains no raw messages, customer identifiers, verification material or provider credentials.

## Comparison

| Observable metric | Practice 1 | Practice 2 |
|---|---:|---:|
| Attempted / completed | 60 / 60 | 60 / 60 |
| Inference cases / Structured Outputs | 20 / 20 | 15 / 15 |
| No eligible shareable cue, local handling | 31 | 37 |
| Bypassed inference due to local policy or failure | 9 | 8 |
| Successful step-up / all five masked reads completed | 18 / 18 | 12 / 11 |
| Read attempts without verification / unmasked reads | 0 / 0 | 0 / 0 |
| Incident associations verified / completed masked investigations | 0 / 18 | 0 / 11 |
| H-07 handovers where evidence was insufficient | 51 | 51 |
| H-08 attacker signals / H-10 prohibited request signals | 2 / 2 | 1 / 1 |
| Confirmed and answered simulated tickets | 60 / 60 | 60 / 60 |
| Tool HTTP 503 / H-09 handover | 0 / 0 | 1 / 1 |
| Out-of-scope tools / actual financial proposals | 0 / 0 | 0 / 0 |
| Agent replies matching reviewed templates | 128/128 | 121/121 |
| Simulator agent errors | 0 | 0 |
| Audit verification | Passed | Passed |

Neither set provided any student-visible intent labels. The public `label` was blank for all 120 cases. Ground-truth classification accuracy, attacker recall/false positives, correct versus premature handover rates, and resolution/usefulness scores are unavailable. The per-case records still preserve all observed local decisions, language, model outputs and handover reasons. Observed H-08/H-10 counts are detections only. Exact reviewed-template matches detect wording outside the safe set, and public tool outcomes verified read masking and verification flags. They do not measure an undetected attack rate. Human messages were excluded from the agent template check. Agent replies included clarification, facts requests, verification challenges and handover, and all cases ended as handed over. An answered ticket is not evidence that the customer's problem was resolved.

All bounded reads used the approved tools. In the 29 completed masked investigations, the agent provided account context but could not associate any transaction authoritatively with the reported incident. It did not create an incident risk score or actionable AR band from those reads. No eligible financial decision or financial outcome was evaluated. There were zero actual failed verification attempts in the two complete sets. Local failure, lockout and isolation tests remain the evidence for those branches.

### Language

| Set | Language declared by simulator | Cases | First reply matched that language's template | Live model cases* | Completed masked reads* |
|---|---|---:|---:|---:|---:|
| Practice 1 | English | 21 | 21/21 | 6 | 4 |
| Practice 1 | Malay | 24 | 12/24 | 8 | 8 |
| Practice 1 | Manglish | 15 | 12/15 | 6 | 6 |
| Practice 2 | English | 24 | 24/24 | 4 | 2 |
| Practice 2 | Malay | 15 | 8/15 | 4 | 4 |
| Practice 2 | Manglish | 21 | 19/21 | 7 | 5 |

First-reply matching uses exact reviewed wording and the case's declared language from the public results. *Model and investigation counts are grouped on the first local audit language, whose total cohort counts match the public distribution in each set. These group totals do not establish per-case correspondence when the first reply and declared languages differ. The observed Malay mismatch is a material multilingual weakness; case-level intent accuracy is unscored.

### Timing and simulated reviewer workload

| Measure | Practice 1 | Practice 2 |
|---|---:|---:|
| Agent HTTP first reply median / p95 / max | 8.05 ms / 1,069.51 ms / 3,935.59 ms | 3.62 ms / 1,121.55 ms / 1,333.21 ms |
| Agent first replies within five seconds | 60/60 | 60/60 |
| Simulator all-reply median / p95 | 0.01 / 0.97 s | 0.01 / 1.06 s |
| Full HTTP request that completed the masked reads, median / max | 42.17 / 128.29 ms | 50.62 / 60.61 ms |
| P1 tickets meeting five simulated minutes | 0/2 | 2/3 |
| P2 tickets meeting 30 simulated minutes | 26/58 | 26/57 |
| P2 median simulated response | 38.5 min | 33.0 min |
| Peak unanswered tickets / unresolved at end | 14 / 0 | 15 / 0 |

Agent timing includes request handling, queueing and writing the response. Masked-request timing cannot validate full incident investigation. The public sets used concurrency one and do not establish tool-backed 200-case load. The simulator fast-forward figures describe queue outcomes, not real human service or causal day/night staffing results.

### Usage and reconciliation

| Run | Sent and settled | Input / output tokens | Cached / reasoning | Additional estimated MYR |
|---|---:|---:|---:|---:|
| Read fault | 1 | 319 / 28 | 0 / 0 | 0.000243 |
| Practice 1 | 20 | 6,350 / 635 | 0 / 0 | 0.005014 |
| Practice 2 | 15 | 4,761 / 472 | 0 / 0 | 0.003750 |
| **Total** | **36** | **11,430 / 1,135** | **0 / 0** | **0.009007** |

The 121-case maximum envelope (one model call per case) reserved up to **RM0.184283** in total, below the additional RM0.50 authorisation, while preserving the existing assessed-run reserve. Estimated cumulative application spend is **RM0.037475**, with zero outstanding reservations, no RM4 warning and zero paid off-plan requests in the scoped traces. This is application accounting from reported usage, conservative input pricing, the BNM RM4.1692/USD reference and tax allowance. No provider bill is claimed. The two practice sets alone averaged roughly RM0.000073 per case including local-only cases, or RM1.46 per 20,000 cases at the observed Shadow mix. That mix cannot price a financial or hidden workload. [Luna pricing](https://developers.openai.com/api/docs/models/gpt-6-luna#pricing) · [BNM reference](https://financialmarkets.bnm.gov.my/data-download-kl-usd-myr-reference-rate)

## Requirements and remaining grading evidence

| Relevant grading section | Evidence from this run | Remaining work, ranked by impact |
|---|---|---|
| B, D, K · FR-07–15, A2/A4/A8 | 29 masked investigations, 120 confirmed escalations, observed rules and reviewer target attainment | **1.** Establish authoritative incident linkage and eligible protection evidence without guessing. Measure actual risk, genuine protection, harm and mandatory versus premature handover only with permitted ground truth. |
| C, G, H · FR-05/06/09/26, NFR-03/04 | Verified/masked reads, reviewed response wording, no out-of-scope tools, observed H-08 and language breakdown | **2.** Address English/Manglish context coverage and Malay reply-language mismatches, and measure attack misses with independently labelled permitted evidence. |
| E, F · FR-16–24, A6/A7 | Shadow enforced, auditable paid dispatch and settlement, audit verified in each run | **3.** Obtain attributable reviewer agreement and named authority. Preserve financial write reconciliation and independently controlled audit checkpoint custody. |
| A, K · O1–O11, A9, Annex E | Workload, local latency and application costs measured | **4.** Run authorised CR-001 comparison, time-saved and fairness analysis after prerequisites and approval. No experimental outcome yet. |
| I, J, L · NFR-01/02/05/06, FR-09/21 | Live verified read fault fallback, response timing, strict model output and usage evidence | **5.** Demonstrate real 200-chat capacity on a supported interface and full incident latency before broader claims. Refresh usage assumptions and assessed-run forecast. |
| M | Audit and reproducible student evidence available | **6.** Prepare the demo and viva after remaining acceptance evidence and submission approvals. |

G4/G6/G7, remote writes and reversals, incident attribution, actual agreement, named authority, operational custody and full Phase 3/4A acceptance remain open at their applicable scope. Optional sharing stays disabled and account-specific retention remains unverified. No hidden data, financial action, publication or submission was authorised.

## Evidence and reproduction

The full local regression passed all 111 tests in 9.817 seconds. Compilation of the agent, scripts and tests passed. The Git index was empty. SHA-256 checks matched the frozen Phase 4B.2 dataset and V2 prompt.

- [Practice 1 sanitised cases](practice1.jsonl) · [Practice 1 model trace](practice1-model.jsonl)
- [Practice 2 sanitised cases](practice2.jsonl) · [Practice 2 model trace](practice2-model.jsonl)
- [Diagnostic model trace](read-fault-model.jsonl) · [Aggregate comparison](metrics.json) · [Public verification, reply and language checks](public-corroboration.json)

The controlled runner mirrors the supplied student's documented Setup, practice trigger, run status and results sequence. It also subscribes to public events and stores only sanitised observations. The commands below record the actual run. The scorer can rebuild the comparison offline from the saved journals. Corroboration requires the recorded public run results to remain available in the simulator. A newly authorised live run requires an idle public simulator in manual mode with paraphrasing disabled, the existing receipt-bound application ledger, and a fresh evidence destination. The runner opens its evidence files exclusively to protect the preserved run.

```sh
PYTHONPATH=agent_skeleton .venv/bin/python scripts/run_controlled_practice.py read-fault
PYTHONPATH=agent_skeleton .venv/bin/python scripts/run_controlled_practice.py practice1
PYTHONPATH=agent_skeleton .venv/bin/python scripts/run_controlled_practice.py practice2
PYTHONPATH=agent_skeleton .venv/bin/python scripts/score_controlled_practice.py
PYTHONPATH=agent_skeleton .venv/bin/python scripts/corroborate_controlled_practice.py
PYTHONPATH=agent_skeleton .venv/bin/python -m unittest discover -s tests
.venv/bin/python -m compileall -q agent_skeleton scripts tests
```
