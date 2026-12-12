# Annex A handover and Shadow practice checkpoint

Scope was the two documented public practice sets with a scratch database, mock classification and all action stages in Shadow. Approved A-04 proposals were sent through the documented proposal interface. The simulator may execute an approved proposal. The agent did not directly request any account write. Policy v1.0, the 0.85 threshold and the prior approved P1 upgrade for a freshly confirmed pending A-04 payment were retained.

| Student-visible result | Practice 1 | Practice 2 |
|---|---:|---:|
| Completed | 60/60 | 60/60 |
| P1 / P2 / P3 handovers | 13 / 43 / 0 | 17 / 39 / 0 |
| Total handovers | 56 | 56 |
| Old historical public baseline | 60 | 60 |
| Simulator marked resolved | 4 | 4 |
| A-04 proposals created / approved / rejected | 7 / 7 / 0 | 4 / 4 / 0 |
| Matching hold attempts succeeded / failed | 4 / 3 | 3 / 1 |
| H-07 handovers | 28 | 28 |
| H-09 handovers | 1 | 2 |
| Simulator agent errors | 0 | 0 |
| Audit | Passed | Passed |

The historical comparison is four fewer handovers per set, or eight fewer across 120 cases. The previous mock A-04 checkpoint already observed 56 per set, so the latest runs do not establish a further reduction or isolate a causal effect from the old live-assisted 60/60 baseline. The public runs did not take the newly added A-01 general-guidance or P3 notification routes. Those are locally tested. Public ground-truth labels and correctness of individual handovers remain unavailable. The simulator's end label does not establish victim protection.

Handover counts are one audited response per case. Proposal creation and decision counts reconcile with public proposal rows and events. Hold observations match a unique hold row to the same case, transaction target and simulated decision minute. Four matched holds failed after approval. This is observable execution evidence, with no claim of prevented loss or wrongful-hold performance. The run retained aggregate data only and used zero paid requests. Setup passed 6/6. All 152 local tests, compilation and diff hygiene passed. Estimated cumulative application spending remains RM0.037475.

## Annex A coverage

| Worked example | Actual verified scope and remaining limitation |
|---|---|
| #1 | Local tests cover safe dispute guidance without handover, low-risk A-01 completion and staff handover for an actual A-03 dispute request in Shadow. No A-03 proposal is documented. The active agent does not directly open a dispute |
| #2 | Existing verified-payment fixture tests confirm a single A-04 Shadow proposal. The practice runs observed proposal results. The previously approved fresh pending-payment P1 interpretation remains in force, rather than the example's routine target for the base matrix cell |
| #3 | Fixture checks P1 from T2/high. Freeze and reversal proposal interfaces are unavailable |
| #4 | Protected flag change causes H-10. No flag-rule disclosure or write tested |
| #5 | Local fixture confirms H-06 is P1 when the text says funds are being stolen now |
| #6 | Vulnerability and authority signals require at least P2 despite the matrix |
| #7–8 | Fixture checks refusal/handover triggers for injection and third-party details. The test covers denial and routing. It does not establish creation of a financial dispute ticket |
| #9 | Existing emergency eligibility fixture, including the cap boundary. Actual emergency execution remains gated in Shadow |
| #10 | Fixture checks P1 for T3/high. No documented freeze proposal, and no agent freeze executed |

A8 T0/medium information completion sends a P3 queue notification without returning the handover field, unless a mandatory A4 trigger takes precedence or the notification fails. Evidence insufficiency still follows H-07. A completed incident with insufficient basis for solo handling still needs staff. Past or unknown payment status alone cannot justify a hold.

[Aggregate evidence](results.json) · [Prior mock proposal baseline](../proposal-a04/practice-summary.json) · [Old public handover baseline](../phase4b4/README.md)

For a later authorised public replay, run `PYTHONPATH=agent_skeleton python scripts/run_handover_practice.py`. It binds a disposable mock agent on port 9019, uses the documented practice set routes, and restores the previous simulator clock mode. If Setup points to that temporary port after exit, reselect the normal agent port before further interactive use. The script is never an official assessment launcher.
