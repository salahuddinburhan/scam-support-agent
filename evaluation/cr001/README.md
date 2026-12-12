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

The 34 inputs are authored control examples with expected branch decisions derived from Annex A8/Annex E and documented conservative gate interpretations. They have no independent financial outcome labels. **Zero remote attempts.** Timely protection, wrongful holds by group, scam miss, realised handovers, reviewer workload, staff cost and actual policy economics are unavailable. The previously assessed Shadow runs and frozen fictional classification evidence lack eligible linked A-04 outcomes. They therefore cannot provide the missing denominator or the required practice-set A/B comparison. Under A9, the difference would be `2,400 × Δmissed scams + 40 × Δwrong holds + 150 × Δwrong freezes + 12 × Δhuman-handled cases`, where each delta is candidate minus baseline. No term can be populated as a measured effect here.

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
