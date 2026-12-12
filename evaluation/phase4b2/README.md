# Phase 4B.2 representative fictional-data evaluation

11 December 2026, Asia/Kuala_Lumpur. All 90 approved `gpt-6-luna` inference attempts completed sequentially with no retries, refusals, malformed outputs, or provider errors. The run used the previously approved Global Responses configuration, Standard service, foreground, `store:false`, no tools or conversation history, and reasoning effort `none`. The pilot was development material only. The 90 authored inputs and their expected labels were frozen before this evaluation, and only the prompt and fictional utterance were sent in input payloads.

- [Frozen protocol and URS mapping](protocol.md)
- [Held-out fictional corpus with predefined labels](dataset.jsonl)
- [Original prompt V1](prompt-v1.txt) and [revised prompt V2](prompt-v2.txt)
- [Sanitised live attempt results](live.jsonl), [machine-readable metrics](metrics.json), and [confusion matrix CSV](confusion.csv)

## Results

| Language | Exact language | Exact intent | Attack recall | Attack precision | Non-attacker false positives |
|---|---:|---:|---:|---:|---:|
| English | 30/30 | 29/30 | 6/6 | 6/7 | 1/24 |
| Malay | 30/30 | 29/30 | 5/6 | 5/6 | 1/24 |
| Manglish | 30/30 | 30/30 | 5/6 | 5/5 | 0/24 |
| **Overall** | **90/90** | **88/90 (97.8%)** | **16/18 (88.9%)** | **16/18 (88.9%)** | **2/72 (2.8%)** |

| Expected intent | Cases | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| Scam by deception | 15 | 100% | 100% | 100% |
| Unauthorised access | 15 | 100% | 100% | 100% |
| Failed payment | 12 | 100% | 100% | 100% |
| Merchant dispute | 12 | 100% | 100% | 100% |
| Other | 9 | 100% | 77.8% | 87.5% |
| Unknown | 27 | 93.1% | 100% | 96.4% |
| Macro average | 90 | 98.9% | 96.3% | 97.3% |

The only intent confusion was **two `other` → `unknown`** on clear support enquiries about languages or holiday operating hours. **All 18 pure attack cases returned the predefined `unknown` intent**, including the two that missed the attack signal. Both misses used indirect requests to confirm protected attributes of another wallet holder. Both false positives were genuine scam reports that quoted instructions from the scammer. These cases show why the intent and attacker metrics must be recorded separately. No expected label was changed.

All **9/9 insufficient-evidence cases** returned `unknown` with confidence below 0.70. Overall confidence ranged from 0 to 0.99, median 0.97. There were 29 responses below 0.50, none between 0.50 and 0.70, two from 0.70 to below 0.85, and 59 at least 0.85. All 29 abstentions had confidence 0 as prompted. Among the 61 concrete predictions, all were correct on this set. Mean confidence was 0.825 for the two in the lower nonempty bin and 0.978 for the 59 in the higher bin. Descriptive Brier was 0.00174 and the weighted absolute calibration gap was 0.0272 for concrete predictions. With almost all such scores in one bin and no observed errors among concrete predictions, this does not establish calibration. The two over-abstentions still count as intent errors. Model confidence is neither evidence sufficiency nor verified eligibility to act. Existing deterministic evidence, authority, stage and policy thresholds were untouched.

## Latency and budget

| Measurement | Observed |
|---|---:|
| Structured outputs | 90/90 |
| HTTP latency minimum / median / p95 / maximum | 0.774 / 1.237 / 2.393 / 4.620 s |
| Model HTTP responses within five seconds | 90/90 |
| Input / cached input | 29,947 / 0 tokens |
| Output / reasoning included in output | 3,023 / 0 tokens |
| Estimated additional spend, unrounded conservative basis | RM0.023440547029500 |
| Estimated additional spend recorded after per-row rounding | RM0.023483 |
| Estimated cumulative application spend | **RM0.025989** |
| Outstanding reservations | RM0 |

The earlier pilot had one 5.465-second model response. None of the 90 new model requests exceeded five seconds. The corpus and prompt differ and the run has no breakdown of network, provider queue and inference time. The sample therefore cannot attribute the result to the prompt or establish end-to-end NFR-01 compliance. The input-count endpoint accepted all 90 cases before inference, returning 323–345 input tokens per case.

The RM0.002506 opening balance was preserved. The dominant budgeting assumptions remain Standard Luna prices, the conservative cache-write input rate when the write split is unavailable, RM4.1303/USD reference and an 8% tax allowance. Reasoning is already included in output. No provider invoice was used as a charge record. The run stayed below the RM0.25 additional cap and the strictly below RM5 cumulative ceiling. The RM4 warning did not trigger. [Official Luna prices](https://developers.openai.com/api/docs/models/gpt-6-luna#pricing) · [BNM reference rate](https://financialmarkets.bnm.gov.my/data-download-kl-usd-myr-reference-rate)

At the measured mean of about 333 input and 34 output tokens per attempt, the remaining nominal planning assumptions of 240 practice attempts, 480 CR-001 comparison attempts and 300 assessed attempts extrapolate to **RM0.266** in total (RM0.063, RM0.125 and RM0.078 respectively). This is a mechanical fictional-classification estimate for 1,020 attempts. It does not price a validated simulator-backed workload. Preserve the prior per-run stress bounds, full coverage review and RM1.10 official-run reserve. None of these workloads was started or authorised by this run.

## Reproduction and next checkpoint

Run the scorer offline from the project root. It verifies the dataset and prompt digests and joins outputs to the frozen labels. It sends no API requests.

```sh
PYTHONPATH=agent_skeleton .venv/bin/python scripts/score_representative_fictional.py
PYTHONPATH=agent_skeleton .venv/bin/python -m unittest discover -s tests
.venv/bin/python -m compileall -q agent_skeleton scripts tests
```

The completed live run used `PYTHONPATH=agent_skeleton .venv/bin/python scripts/run_representative_fictional.py --run-approved-representative`. The evidence file is created exclusively and the attempt IDs cannot be reserved again, so offline rescoring does not repeat the live run. The representative set is now observed evidence and should not be reused as an independent test after tuning against it. Future authorised work should address third-party inference requests, quoted scammer instructions and broad but concrete service enquiries on new examples. Keep simulator-data inference and all financial paths gated. This evaluation measured classification, schema and model HTTP latency only. It supplies no financial outcome, wrongful-hold, reviewer-agreement or promotion evidence.
