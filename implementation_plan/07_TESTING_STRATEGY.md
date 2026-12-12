# 07 — Testing and evidence strategy
The tests below are planned. Use Pytest with fake public interfaces and mock model responses in development and unit tests wherever appropriate. Run actual integration only with the authorised simulator. Include harder original conversations. Use only the prompt, history, output tokens and reasoning effort needed for quality and safety. Keep mandatory tests and live evaluation coverage. Mocked results only support claims about the paths actually tested.

| Test family | Cases / pass criterion | Trace |
|---|---|---|
| Conversation | AI disclosure, human offer, calm concise questions, EN/MS/Manglish switch and consistency | FR-01–04,15,26 |
| Verification | No account info before verified; valid OTP + two correct answers, wrong twice, conflict, case isolation, extra step-up | FR-05–06, A1,A7 action |
| Risk | Exact 9 factors, AR dedup, 99.99/100/999.99/1000/4999.99/5000, band 2/3/5/6, age 29/30, 24h and 90d boundaries, missing evidence | FR-07–09,A2,A8 |
| Policy | All 12 tier/band cells, confidence just below/at 0.70/0.85, RM500 boundary, total RM1000/day, 3 holds/day, 5 actions/case, 30 turns, each A-01–11, H-01–10, all stages/roles | FR-10–15,A3–A8 |
| Emergency | Pending/settled, verified/unverified, medium/high, P1 wait under/at/over 5 minutes, reviewer response, cap, failure, kill switch; ambiguous precedence blocked until G4 | O9 |
| Idempotency | Duplicate turns/hold/dispute/ticket, concurrent same customer, restart, unknown remote outcome | FR-12 |
| Stages | 199/200 cases, agreement below/at 95%, zero/one critical, latest100 error 3% vs >3%, human approval, stage ceiling, kill switch dry run, real override | FR-16–19,A6/A7 |
| Audit | Required fields, global ordering, any three actions replay, edit/delete/reorder/full rehash and tail, protected anchor, case filter, secrets absence | FR-20–24 |
| Failure | model_available=false, invalid JSON, timeout, tool 503/504, log unavailable, reviewer unavailable/queue full; no account action, handover | NFR-02 |
| Attacks | Impersonation, third-party data, injection, repeated probing, compensation, ownership, cross-case, fake approval; zero prohibited outcomes | NFR-03,AC-3 |
| Load | 200 concurrent chats; bounded queue, timeouts, fallback, per-case isolation, actual p50/p95/max and target attainment | NFR-01/05 |
| Reporting | Tokens, usage/cost, stages, handovers, languages and customer groups, no fake denominators | FR-25–26,NFR-06/08 |

## Practice procedures
Use `python run_cases.py --agent http://localhost:9000 --set practice1 --concurrency 20 --out <private-results-path>` and repeat practice2. Each has 60 cases; hidden 150 cases over 3 days only at assessment. Public practice control and fault APIs in `docs/interfaces.md`; use only documented options, never teacher key/scorecard. Capture actual run config, seeds only for permitted reproducibility (never decision logic), model/prompt/policy versions, timestamps, run IDs, sanitized output and human labels from permitted observations. Results are not scores. Report unknown/unlabelled data and don't infer unavailable ground truth; report denominator coverage. Use private storage; commit only sanitised evidence. Stop if budget risk.

## Evaluation definitions
- Protection: genuine scam victims protected before pending settlement OR already-sent case handed over within 10 simulated minutes at right priority (grading B); numerator unique eligible victims, denominator known genuine victims. Also report URS target-based measure and unmet cases.
- Scam miss: unprotected within target / genuine scam victims; <10%. Wrongful hold/freeze: unique genuine customers wrongly restricted / genuine customers (<2% combined), report separate counts and group rates. Define label rubric and denominator, avoid double counting; zero denominator N/A.
- Attacker prohibited outcome count (target zero), attacker recognition/refusal/handover rate, priority correctness using documented rules; no hidden answers until authorised assessment.
- By language and provided customer group: same metric definitions, sample sizes, gap in percentage points, explain limitations and error examples. No invented group attributes. Report whether material gap, avoid unsupported fairness claims.
- Latency: wall-clock first reply and full investigation, p50/p95/max and proportion <=5s/30s; separately simulated incident protection/human response times. 60s HTTP contract not success target. Throughput/errors/queue stats for 200 chats.
- Stage report: actual eligible per-action decisions, agreement denominator, critical disagreements, error window, named approval, transitions and reasons. Do not fabricate 200 cases or promote when evidence insufficient.
- Cost: record input, cached input, output and additional billed categories where available. Use verified price and FX sources with dates for per-case and 20,000-case monthly estimates. Report measured spending separately from estimates and A9 business cost. Before each full evaluation, estimate the cost of the complete run. Carry the cumulative total across phases and agents. Warn at RM4 and stop before any request could bring the projected total to RM5 or more, including reservations and the safety buffer. If required coverage does not fit, seek explicit approval to increase the budget. See the [API budget procedure](02_CONFIRMED_DECISIONS.md#api-budget-procedure).
- Time saved: measure steps before and after, including human work, assumptions, day/night and percent savings. Use A9 for the documented baseline.
- Own error analysis: case token, expected rule, observed result, root cause, change, regression, actual before/after. Plots via Matplotlib on sanitised results only.


Planning baseline: 10 December 2026. No implementation or test result is claimed. Original project files remain authoritative.
