# Time-saved worksheet

This worksheet covers the [assignment brief §8](../../ASSIGNMENT_README.md#8-time-saved), URS Annex A9 and rubric A. The four public mock Shadow arms completed 60 cases each. After values are measured median minutes with sample count in parentheses. A sample is a case, turn, ticket or proposal depending on the row.

| Step | Before, manual minutes | After Practice 1 0.85 | After Practice 1 0.80 | After Practice 2 0.85 | After Practice 2 0.80 | Interval |
|---|---|---:|---:|---:|---:|---|
| First agent response | Unavailable | 0.000034 (60) | 0.000035 (60) | 0.000035 (60) | 0.000036 (60) | Wall-clock HTTP request handling at the agent |
| Clarification to next customer message | Unavailable | 1 (85) | 1 (85) | 1 (81) | 1 (81) | Simulator conversation clock |
| Verification challenge to first check result | Unavailable | 1 (34) | 1 (34) | 1 (30) | 1 (30) | Simulator clock, includes failed first checks |
| Masked investigation reads | Unavailable | 0.000251 (68) | 0.000249 (68) | 0.000246 (58) | 0.000249 (58) | Wall-clock sum of tool-call spans for turns with at least five returned reads |
| Chat start to handover | Unavailable | 3 (56) | 3 (56) | 2 (56) | 2 (56) | Simulator clock, from case start to handover end reason |
| Daytime ticket to reviewer answer | Unavailable | 11 (24) | 11 (24) | 11 (27) | 11 (27) | Simulator clock, all answered priorities |
| Night ticket to reviewer answer | Unavailable | 49 (32) | 49 (32) | 44 (29) | 44 (29) | Simulator clock, all answered priorities |
| A-04 proposal to reviewer decision | Unavailable | 12 (7) | 12 (7) | 3 (4) | 3 (4) | Simulator clock, from proposal creation to decision |
| Chat start to simulator resolution | Unavailable | 4 (4) | 4 (4) | 4 (4) | 4 (4) | Simulator clock, resolved cases only |
| Customer contact to genuine protection or closure | Unavailable | Unavailable | Unavailable | Unavailable | Unavailable | Authoritative customer outcomes unavailable for the whole cohort |
| Staff active minutes by step and total | Unavailable | Unavailable | Unavailable | Unavailable | Unavailable | Reviewer timestamps measure elapsed waiting and provide no active staff time |
| Measured minutes saved per step or per case | Unavailable | Unavailable | Unavailable | Unavailable | Unavailable | Requires comparable manual and assisted observations on the same clock |

Annex A9 gives illustrative first-human-response times of 25 minutes in the day and 180 minutes at night. Those are scenario assumptions. Current reviewer waits begin at ticket creation and use simulated minutes. No corresponding manual observations were collected. The fast wall-clock measurements come from the local mock and cannot be converted to staff time or added to simulated minutes.

If paired manual observations become available, calculate step saving as manual minutes minus assisted minutes using the same endpoints. Measure staff active time separately from elapsed customer time and keep failed and unresolved cases in the denominator where applicable.

[CR-001 run methodology and aggregate evidence](../../evaluation/cr001/README.md#public-mock-shadow-comparison) · [Earlier Shadow timing evidence](../../evaluation/phase4b4/README.md#timing-and-simulated-reviewer-workload)
