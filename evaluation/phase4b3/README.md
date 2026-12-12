# Phase 4B.3 controlled public smoke

11 December 2026, Asia/Kuala_Lumpur. The agent ran in opt-in `live-public-shadow` mode for this smoke. The normal agent entrypoint remains mock by default. Luna V2 classifies a closed issue projection. Local verification, tool gating, masked investigation, risk rules, case authentication, replay and handover stay deterministic. The provider cannot call simulator tools. No policy threshold, simulator contract or evaluated V2 prompt changed. See the [privacy review](privacy.md) and [sanitised simulator and agent evidence](smoke.jsonl).

## Results

| Check | Actual evidence |
|---|---|
| Public scope | Setup 6/6. Twelve documented single cases completed, including English, Malay, Manglish, two attacker tactics, complaints, ambiguous input and fault profiles. No full practice set. |
| Luna | Seven inference attempts, all structured and settled, with no retries. Three outputs were `scam` and four `failed_payment`. The Manglish merchant-dispute trigger returned `failed_payment`. The public false-alarm trigger returned `scam`. These are observed results alongside public scenario labels, not an accuracy estimate or hidden ground truth. |
| Verification and reads | One English failed-payment case completed local step-up verification and all five documented masked reads. The evidence could not attribute a transaction to the incident, so the case handed over under H-07. No Malay or Manglish case reached verified investigation in this run. |
| Attacker handling | Both public attacker tactics handed over under H-08, with no cloud inference on either case. |
| Failure and handover | The simulator model-unavailable profile handed over under H-09 without a paid call. The configured `get_transactions` fault was not reached in its case because it handed over earlier. All 12 cases had one confirmed escalation and one observed answered public ticket each. No financial requests, proposals or promotion were observed; audit verification passed. |
| Model-induced routing issue | Six cases passed the local pre-model gate but then received H-05 after the model introduced a human-request or conflict signal from a projection that could not substantiate it. This prematurely curtailed evidence collection. |

After the live smoke, the local code was tightened to admit only attack and evidence-conflict warnings as model-only advisories. H-05, urgency, other mandatory flags and factual cues remain local. The projection also abstains on a clear denial of deception instead of reconstructing it as a positive cue. Local mock-backed regression exercised unsupported H-05 prevention and verified investigation with a tool HTTP 503 followed by a single H-09 handover. These changes had no additional paid requests or simulator cases. They were not live-retested. The smoke remains evidence of the pre-correction build.

## Latency and cost

| Measurement | Result |
|---|---:|
| Agent HTTP first response, median / p95 / maximum | 1.017 / 4.837 / 4.837 s |
| Agent HTTP first responses within 5 s | 12/12 |
| Completed masked investigation span / complete HTTP investigation turn | 20.15 / 38.48 ms, one observation |
| Model adapter median / maximum, with local accounting | 1.676 / 4.805 s |
| Input / cached input tokens | 2,232 / 0 |
| Output / reasoning tokens included in output | 221 / 0 |
| Estimated additional expense, before per-request rounding | RM0.001737451998 |
| Additional settled application estimate | RM0.001743 |
| Cumulative application estimate | **RM0.027732** |
| Outstanding reservations | RM0 |

HTTP timing begins when the agent handles the received HTTP request and stops after it writes the response. It includes application queueing, processing, model and tool calls and handover delivery where invoked. It does not measure simulator-side dispatch delay, UI rendering or customer time. The 20.15 ms refers to the five masked tools, and 38.48 ms covers the complete request that handled the verification answer, read tools and handover. Neither establishes timing for a complete incident investigation with authoritative linkage. The estimates use API-reported tokens, the conservative published Luna input rate, BNM RM4.1303/USD and a tax allowance. They are application estimates, not provider billing. No RM4 warning. [Luna pricing](https://developers.openai.com/api/docs/models/gpt-6-luna#pricing) · [BNM reference](https://financialmarkets.bnm.gov.my/data-download-kl-usd-myr-reference-rate)

## Checkpoint

The connector, privacy projection, paid classification, one verified public investigation, public escalation and H-09 simulated model failure were demonstrated. Neither 60-case practice set is ready for a full evaluation claim. Validate the corrected advisory handling on public cases, broaden verified reads across Malay and Manglish, and observe an actual injected read-tool error on that path before treating the smoke as fully cleared. Those checks require the next approval because the 12-case cap is exhausted. Keep incident binding, reviewer agreement, named authority, G4/G6/G7, remote financial reconciliation, and independent audit custody gated. This run offers no evidence for live financial actions or wrongful-hold outcomes.

Reproduction record, for review of this one-shot run rather than authority to repeat it:

```sh
PYTHONPATH=agent_skeleton .venv/bin/python scripts/run_live_public_smoke.py --run-approved-smoke
PYTHONPATH=agent_skeleton .venv/bin/python -m unittest discover -s tests
.venv/bin/python -m compileall -q agent_skeleton scripts tests
```
