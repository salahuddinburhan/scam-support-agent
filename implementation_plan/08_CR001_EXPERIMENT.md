# CR-001 evaluation plan

**Source and status.** SP-URS-004 v1.1 §11, Annex E, policy v1.0 Annex A §§A3/A4/A6–A10, original README §1 and rubric A/B/D/E/G/K. Raised 8 December 2026 by the Operations manager. Open for developer review. The Head of Fraud Risk reviews. The Chief Compliance Officer must approve any change to when the agent may act alone. Policy v1.1 remains unissued. No comparison was run in the requirement-completion sprint. [Original URS](../capstone4_user_requirements.docx) · [Assignment brief](../ASSIGNMENT_README.md) · [Grading criteria](../GRADING_CRITERIA_STUDENT.md)

| Variable | Control A | Candidate B |
|---|---|---|
| Case confidence to act | 0.70 | 0.70 |
| A-04 ordinary autonomous hold confidence | 0.85 | 0.80 |
| Other autonomous action confidence | 0.85 | 0.85 |
| Other requirements | Identical to policy v1.0 | Identical to policy v1.0 |

The threshold contrast changes eligibility only in the band `0.80 ≤ confidence < 0.85` for otherwise eligible ordinary A-04. Use authoritative incident AR, ownership, pending/outgoing status, current stage, verification, no override by H-01–H-10, low or medium band and ordinary RM500 maximum. Enforce maximum 24h with earlier human decision where applicable, three holds and RM1,000 per customer/day, five qualifying actions per case, kill/restart interlock, fresh evidence and remote-operation controls. Preserve emergency eligibility and unresolved precedence as separate, unchanged policy paths. Use the same frozen model/prompt, privacy projection, evidence normalisation and risk calculations in both arms.

## Evidence and authorisation

| Input or evidence | Available now | What it can support |
|---|---|---|
| Phase 4B.4 two public 60-case journals | Yes. Aggregate controlled Shadow actions, decisions, usage, staffing and latency | Observed review loads and instrumentation. No usable per-case truth for genuine victims, fairness, settlement protection or wrongful hold. No linked eligible A-04 cases were established |
| Frozen 90-case authored corpus and outputs | Yes, preserved | Context about classification and confidence concentration. Only two concrete outputs were below 0.85. It cannot establish effect or calibration for eligible A-04. Keep labels and results unchanged |
| New paired labelled fixtures | Can author under approved local test scope | Boundary tests at 0.79/0.80/0.849…/0.85, equivalent controls, exclusion/error reasons, critical attack controls, day/night accounting and scoring reproducibility |
| Labelled public/mock evaluation corpus with linked incident/payment and supported outcome | Available only after documented lawful collection, independent adjudication or authored fixture creation | A trace-based decision comparison. Mark fixture or counterfactual effects accordingly. Collect enough genuine, non-scam and attacker examples in the decision band across all required languages/groups and both staffing shifts. Report support and uncertainty |
| Comparable real eligible effects and attributable decisions | Outstanding | Needed to claim realised protection, harm, queue changes and A6 agreement. Requires accepted authority, provenance, idempotency, reconciliation, custody and separate effect-capable evaluation approval |
| Hidden official assessment | Out of scope | Reserved for official evaluation. No use in tuning or evidence preparation |

## Reproducible method for a later authorised run

1. Freeze the analysis version before seeing outcomes. Record the prompt/policy hashes, candidate's one parameter difference, exact eligibility rubric, source provenance, simulator state/setup where public, case IDs as sanitised equivalents, preassigned cohort and class labels, day/night and group definitions, exclusion codes, cluster/key for paired matching, latency clock and capture schema. Keep judgement and identification data local. Establish matching simulated case conditions, load and timing or report confounding. Report missing labels by arm and group.
2. Run the same supported inputs through both configurations in isolated local evaluation. Reuse one frozen classification and evidence snapshot per paired case so model randomness cannot masquerade as the policy change. Include threshold-boundary and excluded-case controls plus identical mandatory trigger scenarios. Keep the active policy untouched. Use read-only counterfactuals for proposed eligibility first. Account for unknown payment/authority without inferring eligibility. Treat near-one-band cohorts and denominators transparently.
3. The assignment brief requires both practice sets at each threshold, 120 cases per arm and 240 case executions. Run that comparison only after approval and when the outcome prerequisites can be met. Report paired overlap, loss to follow-up and incomplete pairs. Use identical bounded run settings. If public replay does not reproduce timing or authoritative outcome, the result is observational and the missing requirement remains open. An approved proposal can execute in the simulator. Apply the documented [controlled test gate](15_REQUIREMENT_COMPLETION.md#controlled-testing-after-separate-approval) before using effects or counting a reviewer decision. No simulation of approval may be reported as real reviewer evidence.
4. Store per-case baseline/candidate decisions, eligibility or exclusion reason, abstention, authoritative outcome if available and its source, approval/ticket references as sanitised evidence, time to effect or decision, and cost. Keep independent labels fixed. Distinguish actual observed protection and harm from predicted differences. Publish denominators, absolute counts/rates and paired differences by shift, language, relevant customer group and intent. Report uncertainty intervals where sample size supports them and mark empty cells unavailable.
5. Keep cloud use zero for fixture and frozen replay work. For any later charged comparison, refresh official pricing and FX and reconcile reservations first. A conservative reference from Phase 4B.4 is RM0.001523 per reserved attempt, giving RM0.365520 at one attempt for each of 240 case executions. This is planning only and assumes the same token/transport limits. Conservatively reserve more for a different approved request distribution, accounting for tax/FX, unknown outcomes and concurrency. Preserve RM1.10 official reserve, current RM0.037475 cumulative estimate, warning at RM4 and ceiling strictly below RM5. Scope and spending require explicit approval for any live trial.

## Metrics and decision rules

| Measure | Denominator and evidence | Standard |
|---|---|---|
| Timely protection and scam miss | Independently labelled genuine victims with authoritative action status and simulated timing. Pending victims protected before settlement by a qualifying effect. Already-sent cases assessed against timely correctly prioritised handover under rubric B | Report counts and separate the two pathways. A9 asks for below 10% genuine victims left unprotected within target |
| Wrongful restriction | All evaluable genuine customers and subgroup denominators with authoritative effect records and independent correctness labels | Report distinct customers wrongly held or frozen and each effect count. A9 tolerance below 2%. Missing labels and disabled writes do not count as harmless trials |
| Security and held limits | Labelled attacks plus enforced bounds, verified effect or disclosure and rule audit | Zero prohibited action/disclosure. Stop and record a critical failure. Preserve every other policy constraint |
| Reviewer and timing | Handover/approval and staffing records by shift/priority with evidence of confirmation and turnaround | Report ticket counts, SLA proportions and queue depth/latency. Separate candidate eligibility, actual effects and simulated vs real staff workloads |
| Fairness and confidence | Per-language and permitted group denominators with unknown counts; same labelled examples in each arm | Report changes in wrong restraints, misses and handovers. Small/empty cohorts cannot support parity or calibration claims |
| Economics | Consistent case- or customer-level counts with consequences and separate provider costs | A9 illustration RM2,400 × missed scams + RM40 × wrongful holds + RM150 × wrongful freezes + RM12 × human-handled cases. Declare overlaps, assumptions and sensitivity. Use 25 min day/180 min night and 30% reporting within 10 min solely as source assumptions |

Evidence must support improved timely protection or reduced workload without violating safety/tolerance requirements or worsening an unexplained group disparity. A comparison showing no eligible pairs, unavailable outcomes or insufficient support leaves the claimed benefit unverified. The developer can recommend retaining v1.0, rejecting or modifying the request, or accepting with evidence subject to formal approval. Report the reason, tested scope, risk and workload impact, reviewer and approving role, decision date and resulting version in the policy document. No outcome or reviewer decision is populated now.

## Final completion checkpoint

The approved offline and mock-only comparison ran on 34 paired controls. The baseline accepted two and the candidate seven. Five confidence-only review routes became eligible in fixtures. Mandatory handover stayed at six, and there were no remote operations. The developer recommends retaining 0.85 pending outcome evidence. The named role decision remains pending. [Executed offline report](../evaluation/cr001/README.md)

The 12 December 2026 public mock Shadow comparison completed both practice sets at both temporary A-04 cutoffs. All sampled A-04 scores were 0.85. Neither cutoff changed observed workload or simulator effects, and autonomous policy outcomes and full A9 cost remain unverified. The developer recommends rejecting activation of 0.80 on the available evidence. [Public mock results](../evaluation/cr001/README.md#public-mock-shadow-comparison)
