# Time-saved worksheet

Source requirement is [assignment brief §8](../../ASSIGNMENT_README.md#8-time-saved), URS Annex A9 and rubric A. The customer interval starts at the initial contact and ends at protection or closure. The labour interval sums staff active work across all roles. The current Shadow evidence has no comparable measured human closure or active minutes, so a measured before/after saving is unavailable.

## Observed and source inputs

| Measurement | Before | After / reference | Unit and interpretation |
|---|---:|---:|---|
| Agent first reply, median | — | 8.05 / 3.62 | Real ms, Practice 1 / 2. Time to a reply at the agent HTTP boundary |
| Agent first reply within 5 s | — | 60/60 / 60/60 | Per set, concurrency one |
| Completed masked investigation HTTP turn, median | — | 42.17 / 50.62 | Real ms, Practice 1 / 2. Includes that HTTP turn only, no incident closure |
| First human response, daytime | 25 | 11.5 (6-case and 16-case P2 cohorts) | A9 illustrative baseline vs measured simulated minutes from opened ticket to reviewer answer |
| First human response, night | 180 | 89.5 (6 cases) / 229.0 (16 cases) | A9 illustrative baseline vs measured simulated minutes, distinct P2 loads |
| Reviewer workload, public practice | — | 60 / 60 answered, peak 14 / 15 unanswered | Practice 1 / 2. Ticket volumes, queue depth and scenario staffing are distinct from time actively spent |
| Public P2 reviewer response | — | 38.5 / 33.0 | Median simulated minutes, shifts pooled. Metrics from distinct public sets |
| Per-case absolute time to real protection or resolution | Unavailable | Unavailable | Endpoints and comparable clocks absent, no protective effects in Shadow |

Source observations and methodology. [Public timing and workload](../../evaluation/phase4b4/README.md#timing-and-simulated-reviewer-workload) · [6-case day/night workload](../../implementation_plan/12_PHASE3_CLOSURE_SPRINT.md#day-and-night-reviewer-baseline) · [16-case comparison](../../evaluation/phase4a/README.md#reviewer-workload)

For a sensitivity comparison of **waiting only**, subtract the simulation ticket median from the illustrative A9 response baseline. The result is +13.5 minutes day, +90.5 at the low night load, and −49.0 at the higher night load. A positive number indicates a shorter modelled wait. Baseline starts at initial human response measurement and the after values start at ticket open, so the comparison is indicative. None is a measured saving or staff labour reduction. Keep waiting, real request seconds and human labour in separate columns.

## Per-case active labour sensitivity

These are editable planning assumptions in minutes, with no manual time study to validate them. Staff active time includes review and approval if a role is involved.

| Step | Illustrative before | Faster review | Central review | Extra rework |
|---|---:|---:|---:|---:|
| Human intake and clarify | 2 | 0.5 | 1 | 2 |
| Human verification effort | 2 | 0.5 | 1 | 1.5 |
| Human investigation | 3 | 1 | 2 | 3 |
| Human decision/review, approval and closure | 2 | 2 | 3 | 3.5 |
| **Staff active total** | **9** | **4** | **7** | **10** |
| **Illustrative minutes saved per case** | — | **5** | **2** | **−1** |
| **Illustrative percent reduction** | — | **55.6%** | **22.2%** | **−11.1%** |

Formulas

- Staff active minutes = sum of active phase durations, or the sum over roles if multiple staff participate. Elapsed minutes are computed independently from event timestamps.
- Minutes saved = comparable baseline labour minutes − after labour minutes. Percentage = minutes saved ÷ baseline labour minutes × 100, when baseline exceeds zero.
- Estimated total labour hours saved = eligible cases × mean paired minutes saved ÷ 60. Preserve the denominator and confidence/uncertainty. Do not multiply these assumptions by the observed Shadow ticket count as if validated.
- Customer time = timestamp of first qualifying protective effect or true closure − first contact on the same clock. Record queue, clarification, verification, investigation and approval timing separately if available. If steps overlap, use the event interval for elapsed time instead of summing individual durations.
- Human workload = tickets by shift/priority, issues per staff or per active hour when staffing/service records exist, response target attainment, peak unanswered depth and unresolved count. Cases handed over and answered are not necessarily closed.

## Capture sheet for a comparable manual evaluation

For each consented and permitted case pair retain an anonymised case key, intent, language, priority, shift, load, first contact, verification completion, completed incident evidence, ticket opening, reviewer start/stop, decision, follow-up, protective effect or closure, and source/clock. Enter each staff phase's active minutes and mark unavailable fields blank. Pair or stratify like-for-like cases, include retries and approvals, and keep failures/abandonment in the denominator where relevant. Report median, spread, matching exclusions, sum and percentage only after both end points are obtained. Current measured labour and end-to-end customer savings remain **unavailable**.
