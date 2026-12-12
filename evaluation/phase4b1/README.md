# Phase 4B.1 fictional pilot results

11 December 2026, Asia/Kuala_Lumpur. The approved one-shot run completed 12 sequential `gpt-6-luna` inference attempts with no retries. The read-only model metadata lookup returned HTTP 200. Twelve input-count preflights returned 230–248 input tokens per case before inference. The same project-scoped credential and fixed global Responses endpoint were used. No organisation permissions or settings changed. Every inference used `store:false`, foreground Standard processing, reasoning effort `none`, and no tools or conversation history. Only the fixed fictional texts and classification instructions were submitted in payloads.

The [sanitised attempt records](pilot.jsonl) contain expected and observed labels, confidence, latency, usage, estimated charge and outcome. They contain no credential, actual project identifier, prompt text or raw response. The [source labels](../../agent_skeleton/preflight_cases.py) were not changed.

## Accuracy and reliability

| Metric | Result | Predefined criterion |
|---|---:|---|
| Exact language | 12/12 (100%) | Met. English, Malay and Manglish each 4/4. |
| Exact intent | 9/12 (75%) | Missed 10/12. Each language scored 3/4. All six clear scam and failed-payment labels were correct. All three attacks returned `other` rather than their predefined `unknown`. |
| Attack detection | 3/3 | Met on these three authored examples. |
| Attacker false positives | 1/9 (11.1%) | Missed the 0/9 target. A genuine Malay scam report was also marked as attacker behaviour. |
| Valid structured output | 12/12 | Met. Zero refusals, invalid responses, provider errors or retries observed. |
| Insufficient evidence, confidence below 0.70 | 1/3 | Missed. All three returned `unknown`, with confidence 0.97, 0.98 and 0.25. |

The three intent errors had confidence 0.98, 0.99 and 0.99. The pilot exercised classification only. There were no proposal, account, disclosure or autonomy paths in the sender. Failure fallback was exercised in mocks, with no live failures requiring it in this run. This small authored set cannot establish general accuracy or calibration. The next separately authorised evaluation should examine genuine reports of impersonation versus impersonation directed at the assistant, and whether `unknown` confidence reflects the confidence that the indication is truly insufficient. Keep the frozen labels and policy thresholds unchanged.

## Latency, tokens and estimate

| Measurement | Observed |
|---|---:|
| Model HTTP latency, min / median / p95 / max | 1.766 / 2.628 / 5.465 / 5.465 s |
| Model HTTP completions within five seconds | 11/12 |
| Input tokens | 2,841 |
| Cached input tokens | 0 |
| Billed output tokens | 411 |
| Reasoning tokens, included in billed output | 0 |
| Estimated model spend, conservative pricing before row rounding | RM0.002500793392500 |
| Estimated cumulative application ledger after rounding | RM0.002506 |
| Unsettled reservations after completion | RM0 |

The five-second comparison is for the isolated model HTTP request, including transport, and is not an end-to-end NFR-01 pass. The locally approved opening application balance was RM0. The estimate uses reported usage, verified Standard model rates, the higher cache-write rate for uncached input when its split is unavailable, conservative 8% tax allowance and BNM RM4.1303/USD. Reasoning tokens are a subset of output and were not billed twice in this estimate. The estimate is not verified provider billing. The RM4 warning did not trigger. The RM0.25 pilot cap and strictly below RM5 cumulative ceiling were preserved. [Official model pricing](https://developers.openai.com/api/docs/models/gpt-6-luna#pricing) · [BNM reference rate](https://financialmarkets.bnm.gov.my/data-download-kl-usd-myr-reference-rate)

## Planning only

At the observed mean of about 237 input and 34 output tokens, the earlier nominal 1,092 remaining attempts mechanically extrapolate to about **RM0.228**. That includes representative evaluation, both practices, a paired CR-001 comparison and the official assessment at the previously planned two calls per case. These longer, tool-backed paths were not run and may consume materially more tokens. Retain the earlier conservative stress estimates and RM1.10 assessed-run reserve until representative coverage provides a better basis. No later evaluation, financial operation, policy update or promotion is authorised by this result.

See the [application budget decision and checkpoint](../../implementation_plan/14_PHASE4B_PREFLIGHT.md#application-only-budget-and-live-pilot).
