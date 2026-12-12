# CR-001 developer comparison and recommendation

**Recommendation: retain policy v1.0 and the ordinary A-04 autonomous threshold of 0.85.** The offline experiment shows where 0.80 expands eligibility. It supplies no evidence that those additional holds would protect genuine customers in time or meet Annex A9's wrongful-restriction tolerance. Keep the change request open for outcome evidence. No reviewer or Chief Compliance Officer decision has been made. [Annex E and A9](../../capstone4_user_requirements.docx) · [Original assignment instructions](../../ASSIGNMENT_README.md#open-change-request-cr-001)

| Authored paired case decision | v1.0 at 0.85 | Candidate at 0.80 |
|---|---:|---:|
| Ordinary A-04 eligible in the fixture | 2 | 7 |
| Confidence-only, non-solo review route | 7 | 2 |
| Mandatory handover fixture (including unchanged H-07 floor) | 6 | 6 |
| Other blocked case | 17 | 17 |
| Outside ordinary A-04 scope | 2 | 2 |
| **Total pairs** | **34** | **34** |

The five changed cases meet the same non-threshold conditions in both arms. They exercise confidence 0.80, 0.82 and 0.849, an ordinary RM500 boundary, and an eligible T0 medium-band condition. The five hypothetical review routes removed are fixture decisions. They do not measure queue demand or staff work saved.

The controls left both arms blocked on unsupported linkage and direction, missing verification/ownership/freshness, non-pending status, high-risk and other mandatory handovers, stage authority, stop state, per-customer count/value and case limits, duration and restrictive matrix rules. T1 medium remains restricted. An RM900 emergency case and A-05 are outside the experiment. The experiment uses the actual fixture ledger to preview ordinary reservations. Extra case preconditions not represented in that ledger are applied identically in the experimental harness. A diagnostic reservation used to identify threshold-only denial is disposable and never claims or dispatches an operation.

The 34 inputs are authored control examples with expected branch decisions derived from Annex A8/Annex E and documented conservative gate interpretations. They have no independent financial outcome labels. **Zero remote attempts.** Timely protection, wrongful holds by group, scam miss, realised handovers, reviewer workload, staff cost and actual policy economics are unavailable. The earlier Shadow runs and frozen fictional classification evidence lack authoritative case outcome labels. The public mock comparison below adds paired practice evidence but cannot supply those labels. Under A9, the difference would be `2,400 × Δmissed scams + 40 × Δwrong holds + 150 × Δwrong freezes + 12 × Δhuman-handled cases`, where each delta is candidate minus baseline. The offline fixtures cannot populate any term. The public mock comparison populates only the modelled human-handled component.

From the repository root:

```sh
PYTHONPATH=agent_skeleton python scripts/compare_cr001.py
```

[Per-case results and source labels](results.json) · [Controlled experiment plan and remaining evidence](../../implementation_plan/08_CR001_EXPERIMENT.md)

## Frozen public practice comparison

The original instructions ask to run both practice sets under both thresholds and compare genuine protection, wrongful holds, per-language outcomes and night workload with A9 costs. In the saved public runs, every action was in Shadow and no authoritative incident association or verified ordinary autonomous A-04 eligibility was established. Replaying the recorded inputs read-only found 35 live confidence observations and one in the decision interval `[0.80, 0.85)`. The case cannot be attributed to a verified pending outgoing exposure. Changing the numerical threshold cannot repair missing linkage, authority or outcome labels.

| Available observation | Practice 1 | Practice 2 |
|---|---:|---:|
| Cases | 60 | 60 |
| Verified masked investigations completed | 18 | 11 |
| Live confidence observations | 20 | 15 |
| Confidence in sensitivity interval | 0 | 1 |
| Confirmed handovers in the observed Shadow run | 60 | 60 |
| Eligible ordinary holds at either threshold | Unavailable | Unavailable |
| Financial effects, wrongful holds and workload deltas | Unavailable | Unavailable |

The measured Shadow handovers are not candidate-arm handovers. Report no effect denominator or A9 delta, and retain 0.85. This review used only saved student-public evidence, with no new simulator comparison or write. [Machine-readable practice evidence](../final-verification/cr001-practice.json)

## Public mock Shadow comparison

On 12 December 2026 the documented student runner completed all four arms with 60 cases per arm, Setup 6/6, zero reported agent errors and a valid local audit chain each time. Each arm used the mock model and fresh local agent state at concurrency one. The temporary A-04 solo-confidence check compared actual candidate-path confidence with the assigned cutoff. The check recorded pass/fail without changing the production Shadow decision, proposal eligibility, reviewer authority or any active policy file. All stages stayed in Shadow. The 18 A-04 checks in each arm all received 0.85 and passed both cutoffs. The separately logged decision confidences were 0.00 or 0.85 in both arms.

| Public set | At both cutoffs | Handover P1 / P2 / P3 | Night P1 / P2 / P3 | Tickets answered / open at finish | Peak unanswered | A-04 proposed / approved / rejected | Reviewer-approved hold effects matched, success / failure |
|---|---|---:|---:|---:|---:|---:|---:|
| Practice 1 | 60 cases, 4 resolved | 13 / 43 / 0 | 9 / 23 / 0 | 56 / 0 | 14 | 7 / 7 / 0 | 4 / 3 |
| Practice 2 | 60 cases, 4 resolved | 17 / 39 / 0 | 9 / 20 / 0 | 56 / 0 | 11 | 4 / 4 / 0 | 3 / 1 |

Night is a ticket created from 20:00 through 07:59 on the simulator clock. The P1/P2 response target was met for 4/13 and 20/43 in Practice 1, and 8/17 and 19/39 in Practice 2. The same totals and timing distributions appeared in both arms of each set. Ticket counts measure simulated queue demand. Staff active minutes, staffing capacity and time saved are unavailable. The 56 handovers per set repeat the later A4/A8 result. The historical 60 handovers per set came from a different routing version, so the four fewer transfers per set are unrelated to the confidence cutoff. [A4/A8 evidence](../handover-a8/README.md)

| Public set and declared language | Cases | Handed over / resolved | Confirmed proposals | First-turn audited language matches |
|---|---:|---:|---:|---:|
| Practice 1 English | 21 | 20 / 1 | 4 | 21 |
| Practice 1 Malay | 24 | 22 / 2 | 2 | 24 |
| Practice 1 Manglish | 15 | 14 / 1 | 1 | 3 |
| Practice 2 English | 24 | 23 / 1 | 2 | 24 |
| Practice 2 Malay | 15 | 14 / 1 | 1 | 15 |
| Practice 2 Manglish | 21 | 19 / 2 | 1 | 8 |

Language rows are identical at both cutoffs. The student interface supplies declared language, simulator effects and reviewer events for these comparisons. It supplied no usable public intent labels in any of these arms. Same-case, same-target and same-minute approved proposal and hold effects show seven successes and four failures per 120 cases. Genuine victims protected in time and wrongful holds remain **unavailable**, overall and by language. A successful hold alone cannot establish either metric.

A9 models RM2,400 per missed scam, RM40 per wrongful hold, RM150 per wrongful freeze and RM12 per human-handled case. The last component can be applied to the observed distinct cases with a ticket answer or proposal decision. There were 56 per set in each arm, yielding a modelled RM672 per set and RM1,344 per 120-case arm, with RM0 difference on that component. These are modelled scenario costs. The full A9 total and its difference are unavailable without authoritative case outcomes.

**Developer recommendation: reject activating 0.80 on the evidence available.** No A-04 check fell in the interval that would distinguish these thresholds. The public arms establish unchanged mock Shadow routing and measured queue demand under these inputs. They provide no measured gain in timely protection, and the separate authored fixture comparison measures eligibility only. Policy v1.0 stays at 0.85. No named Compliance decision is implied.

### Paid planning estimate

Luna Standard is USD 0.10 per million input tokens, USD 0.01 cached input, USD 0.125 cache-write input and USD 0.50 output. The BNM KL USD/MYR reference rate was RM4.1692 per USD on 11 December 2026. The historical public inference mix cost an estimated RM0.008764 for 120 cases. The same mix projects **RM0.017528** for the full two-arm comparison. At the existing conservative reservation of RM0.001523 per maximum-size request, the bounds are **RM0.091380** for 60 cases, **RM0.182760** for one 120-case arm and **RM0.365520** for 240 cases, with at most one attempt per case and no retries. The bound includes conservative FX and charge assumptions and counts reasoning within output. Actual live case mix can differ. A live Shadow comparison could measure how often scores fall between the cutoffs. It still needs authoritative outcomes and an authorised policy evaluation arrangement to measure the effects of autonomous execution. Recheck pricing, FX and reservations before any separately authorised paid run. This checkpoint used RM0 and keeps cumulative estimated application spending at RM0.037475, the RM1.10 assessment reserve, warning at RM4 and ceiling strictly below RM5. [Official Luna pricing](https://developers.openai.com/api/docs/models/gpt-6-luna#pricing) · [BNM reference rate](https://financialmarkets.bnm.gov.my/data-download-kl-usd-myr-reference-rate) · [Reservation basis](../../docs/submission/ASSESSMENT.md#budget-and-stopping)

### Reproduction

Use the approved public simulator in manual clock mode with paraphrasing disabled. Run one process per arm from the repository root and restore the previous simulator clock mode afterward. This uses the documented public setup, practice and event paths with no access to hidden cases.

```sh
for practice in practice1 practice2; do
  for cutoff in 0.85 0.80; do
    PYTHONPATH=agent_skeleton .venv/bin/python scripts/run_cr001_practice.py "$practice" "$cutoff"
  done
done
```

[Practice 1 at 0.85](public-mock/practice1-085.json) · [Practice 1 at 0.80](public-mock/practice1-080.json) · [Practice 2 at 0.85](public-mock/practice2-085.json) · [Practice 2 at 0.80](public-mock/practice2-080.json) · [Timing worksheet](../../docs/submission/TIME_SAVED.md)
