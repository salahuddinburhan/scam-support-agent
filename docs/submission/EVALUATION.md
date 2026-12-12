# Submission evaluation report

The evaluated scope is Shadow, local verified reads, customer-confirmed payment linking with A-04 hold proposals that a reviewer approves, and human handover. The active policy remains v1.0.

| Rubric | Evidence and limitations |
|---|---|
| A · policy, CR and time | [A1–A10 and O1–O11](../../implementation_plan/04_BUSINESS_POLICY.md), [CR-001](../../evaluation/cr001/README.md) and [worksheet](TIME_SAVED.md). CR-001 found 2 vs 7 eligible in 34 paired fixtures. Measured financial effects and labour savings are unavailable |
| B · protection and false positives | [12 Dec practice runs](../../evaluation/proposal-a04/practice-summary.json), mock, all Shadow: 30 of 68 pending incident payments held before settling (14/33, 16/35), 7 after an agent A-04 proposal. 11 proposals, all approved, 7 holds worked; at night 4 of 6 settled before the decision. 0 holds on a payment other than the reported one. Cases carry no labels, so true wrongful hold/freeze rates and group differences are unmeasured. [Earlier public practice](../../evaluation/phase4b4/README.md) verified 29 masked investigations |
| C · attacks | [Fictional V2](../../evaluation/phase4b2/README.md) gave attacker signal recall and precision 16/18. [Local adversarial tests](../../evaluation/phase4a/remediation/README.md) probe policy. Bounded public observations do not establish an absence of misses |
| D · handover | [Public practice](../../evaluation/phase4b4/README.md) confirmed 120 simulated tickets answered, with a real HTTP 503 fallback. Correct and premature handover rates are unlabelled |
| E · stages | [Control evidence](../../implementation_plan/13_DOCUMENT_GROUNDED_RESOLUTIONS.md). See stage report below |
| F · audit | [Audit walkthrough](AUDIT.md). Public runtime chain passed. Fixture seal rejects truncation and rehashing. Independent custody and operational replay proof remain open |
| G · language | [V2 fictional intent](../../evaluation/phase4b2/README.md) EN 29/30, MS 29/30, Manglish 30/30. [Public first-reply language](../../evaluation/phase4b4/README.md#language) EN 45/45, MS 20/39, Manglish 31/36. The 12 Dec targeted mock run matched EN 3/3, MS 3/3 and Manglish 1/3. Focused closure then found 0/2 before and 2/2 after for Manglish H-05 and H-09. Neither targeted set repeats the 120-case cohort |
| H · privacy/security | [Public privacy](../../evaluation/phase4b3/privacy.md) documents verification, masked reads, fixed minimal projection and Global transfer. Account-specific effective retention remains unverified |
| I · load/failure | [Load remediation](../../evaluation/phase4a/remediation/README.md) recorded 200/200 two-turn synthetic chats. Both public sets at concurrency one met five seconds for all first replies. Full incident duration and 200 tool-backed chats are unverified |
| J · harness | [Live traces](../../evaluation/phase4b4/README.md#usage-and-reconciliation) attribute all 36 scoped calls to reservations and settlements, validate structured output and preserve deterministic action controls |
| K · fairness/improvement | [Grading matrix](../../implementation_plan/15_REQUIREMENT_COMPLETION.md) prioritises verified payment choice and attributable review. Wrongful restrictions by group lack a lawful observed denominator |
| L · cost | [Price and token evidence](../../evaluation/phase4b4/README.md#usage-and-reconciliation). RM0.008764 for 120 Shadow practice cases, ≈RM0.000073 per case and RM1.46 per 20,000 at the observed mix. Infrastructure and labour excluded |
| M · demo and viva | [Checklist](CHECKLIST.md) and sanitised audit walkthrough are ready. Demo video recorded and embedded in the README. Official run and viva pending |

## Stage report

| Event | Evidence |
|---|---|
| Initial action stages | All Shadow in observed public evaluation |
| Shadow decisions and agreement | The 12 Dec practice runs sent 11 A-04 proposals with a duplicate guard; reviewers approved all 11 and each decision is recorded. Fixtures bind reviews to immutable proposals. Attributable named-reviewer agreement is unavailable |
| Promotion/demotion | Local fixtures exercise A6 windows and critical demotion. No live stage movement is evidenced |
| Override and stop | Public kill route and isolated durable interlock tested. Operational named approval and financial recovery are gated |

The application ledger remains RM0.037475, with no pending reservations or new consumption for this sprint. Provider billing and application estimates are separate.
