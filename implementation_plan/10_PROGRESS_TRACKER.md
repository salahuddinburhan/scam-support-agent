# 10 — Progress tracker
Codex and Claude Code use this tracker as the shared record of phase approval, ownership, handover and evidence. The user explicitly approved Phase 0 environment setup on 10 December 2026.

## Phase status and ownership

| Phase | Status | Active agent | Approval or evidence |
|---|---|---|---|
| Planning | Documented | — | User approved design and hybrid workflow. See [confirmed decisions](02_CONFIRMED_DECISIONS.md) and the [decision log](11_DECISION_LOG.md). |
| 0 setup | COMPLETE | — | Local setup, model metadata and Git checks passed. User authorised closure if unverified privacy settings are outside the URS setup gate. G8 remains open before cloud model use. |
| 1 AI core | COMPLETE | — | User approved the completed mock-only scope and explicitly authorised Phase 2. |
| 2 connection | COMPLETE | — | User approved the mock-only checkpoint. Live incident scoring remains gated. |
| 3 controls | BLOCKED | — | User accepted mock-only Shadow, read-only investigation and handover. Closure sprint finished. Full acceptance is open. |
| 4A mock-only, cost-free evaluation | BLOCKED | — | Remediation verified 200-client synthetic load. Full acceptance remains open on tool-backed load coverage, attacker classification and independent custody. |
| 4B.1 fictional pilot | COMPLETE | — | User accepted as feasibility evidence only. |
| 4B.2 representative fictional evaluation | COMPLETE | — | User accepted all 90 cases as the current V2 evaluation baseline. Preserve labels and results. |
| 4B.3 controlled public smoke and targeted regression | REGRESSION COMPLETE, PRACTICE NOT READY | — | User accepted the original smoke. One additional 12-case run verified the live H-05 correction and two Malay read paths. The simulator read-tool fault remained unreached. |
| 4B.4 controlled public practice sets | ACCEPTED WITHIN SHADOW SCOPE | — | User accepted the completed 60/60 + 60/60 run and its documented limits. Full requirement acceptance remains open. |
| Requirement-completion sprint | ACCEPTED | — | User accepted the completed sprint and documented limitations. |
| Final completion sprint | ACCEPTED | — | User accepted the offline CR-001 and retained 0.85 under v1.0. |
| Final assessment readiness sprint | ACCEPTED | — | User accepted bounded verification, frozen CR-001 review and bonus evidence. |
| Final closure sprint | ACCEPTED, FEATURES FROZEN | — | User accepted focused correction and final development. |
| Official assessment | AWAITING ASSESSOR ACCESS OR INSTRUCTIONS | — | User approved one conditional run up to RM1.10. 6/6 Setup and 123 regressions passed. Official student start and result instructions remain unavailable. |
| 4B later evaluation | NOT STARTED | — | CR-001 and official assessment require separate approval and applicable gates. |
| Bonus | NOT STARTED | — | Requires separate approval after core work. |

Record the active agent when work begins or changes hands. Cite the user's explicit approval and scope before changing a phase to `IN PROGRESS`. Use `BLOCKED` for work that cannot proceed and record the blocker. Mark a phase `COMPLETE` when its applicable gate has been satisfied and the user has signed off. Track approval for the next phase separately.

## Latest checkpoint

### 13 December 2026 · Codex · Local practice demo recording

User approved Playwright and FFmpeg for recording only and authorised local mock practice. The scratch mock agent passed all six Setup checks. Captured the daytime A-04 proposal, simulated reviewer approval and verified HELD status, H-08 refusal and handover, verified read-tool HTTP 503 with H-09 handover, Malay replay, protected-case audit and chain check, all eleven Shadow stages, and policy v1.0. Cross-checked the saved 14/33 and 16/35 HELD counts, with 23 outcomes from handover reviewers only and four of six night proposals settled before approval.

Rendered 18 real screen captures with 12 blur regions. Reviewed one final frame per shot. ffprobe confirmed 162 seconds, silent H.264 at 1280×896, 1,516,393 bytes. Original Setup URL and reviewer and clock modes restored. The restored URL points to port 9019 and the original target was unreachable (0/6) after restore. Test agent stopped. No core changes, paid calls, official assessment, staging or publishing. [Recording procedure](../docs/submission/DEMO.md) · [Automation](../make_demo.command)

### 13 December 2026 · Codex · Dashboard navigation cleanup

User requested removing unfinished destinations from the sidebar. Only Overview and Evaluation & Analytics remain as dashboard pages. Old placeholder links return to Overview. Chrome desktop and mobile checks, both existing Node frontend checks and whitespace checks passed. No further frontend phase was started. [Dashboard plan](16_FRAUD_OPERATIONS_DASHBOARD.md#13-december-2026--navigation-cleanup)

### 12 December 2026 · Codex · F2 Overview and analytics ready for user review

User accepted F1 and approved the F2 Overview and Evaluation & Analytics scope. Implemented all six analytics tabs, accessible tables and chart alternatives, explicit evidence sources, cohort boundaries and an allowlisted aggregate manifest. The existing local status projection reports connectivity, policy, stages and a local chain result. Model mode remains unavailable. The six other pages remain placeholders.

The manifest reproduced from saved artefacts. Both Node frontend checks, two existing submission regressions, companion compilation and Chrome desktop/mobile smoke passed. The browser checks covered keyboard tabs, charts, test-mock status transitions, prohibited routes, aggregate-only browser exposure and the unavailable load baselines at 10, 50 and 100. No original evidence or frozen agent, V2, policy or assessment files changed in F2. No new evaluation or paid call. Recorded estimated spend RM0.037475 and official reserve RM1.10. [F2 verification](16_FRAUD_OPERATIONS_DASHBOARD.md#f2-verification-and-user-review)

### 12 December 2026 · Codex · Frontend F1 ready for user review

User approved F1 and the dependency-free HTML/CSS/JavaScript stack. The companion serves the new dashboard at `/dashboard/` and retains the original Explorer at `/`. F1 implements the shell, all eight navigation entries, Overview, provenance labels, and responsive loading, empty and error states. Seven pages are explicitly placeholders. Overview separates saved A4/A8 results, the CR-001 fixture and live agent status from the existing projection. Current model mode is unavailable through that projection.

Passed Chrome smoke at desktop and mobile sizes, actual disposable mock status and disconnect/reconnect transitions, legacy route, Host rejection, asset CSP and no-store, and rejection of audit-export, unknown asset and mutation paths. Both Node frontend checks, two Python submission tests, companion compilation and whitespace checks passed. Screenshots saved outside the repository. No dependency, model, financial, assessment, policy or evidence changes. Cumulative application spending remains RM0.037475. F2 awaits user approval. [Plan and exact startup](16_FRAUD_OPERATIONS_DASHBOARD.md#f1-verification-and-user-review)

### 12 December 2026 · Codex · Fraud Operations Dashboard plan awaiting approval

User authorised planning only. Reviewed the original brief, URS, rubric, simulator contract, existing Explorer, Python companion and available evidence. Proposed a dependency-free read-only dashboard with separate live status, historical evaluation and fixture views. The only live browser contract in the minimum scope is the existing companion status projection. Implementation, dependencies and dashboard tests remain pending. No application, policy, prompt, assessment configuration or evaluation changes. No simulator run or API expenditure. [Plan](16_FRAUD_OPERATIONS_DASHBOARD.md)

### 12 December 2026 · Codex · CR-001 public mock comparison

User approved both public practice sets under temporary A-04 solo-confidence checks at 0.85 and 0.80. Four fresh mock Shadow runs finished 60/60 each. Setup passed 6/6 and local audit passed in each arm, with zero reported agent errors. Each run logged 18 A-04 checks at confidence 0.85. Both thresholds passed them all. The check was diagnostic and left active v1.0, Shadow routing, and reviewer authority unchanged.

At both cutoffs Practice 1 recorded 56 handovers (13 P1, 43 P2, 0 P3), 32 at night, peak 14 unanswered and 7 A-04 approvals (4 successful simulated effects, 3 failed). Practice 2 recorded 56 handovers (17 P1, 39 P2, 0 P3), 29 at night, peak 11 and 4 approvals (3 successful effects, 1 failed). No rejected proposals or unanswered tickets at finish in any arm. The A9 human-handled component models RM672 per set at either cutoff. Genuine victims protected in time, wrongful holds, and the total A9 outcome cost are unavailable without authoritative outcomes.

159 regression tests passed and the runner compiled. No paid use or official assessment. Cumulative estimate RM0.037475, official reserve RM1.10, warning RM4 and strict RM5 ceiling preserved. Developer recommendation is to reject activating 0.80 on the available evidence. CR-001 remains open for outcome evidence and named authority. [Comparison and aggregates](../evaluation/cr001/README.md#public-mock-shadow-comparison) · [Measured time worksheet](../docs/submission/TIME_SAVED.md)

### 12 December 2026 · Codex · Dedicated assessment launcher, code only

User authorised code changes and required the exact `approve paid run` authorisation before any paid call. Added a loopback Luna V2 launcher using the standard authenticated message contract and the assessor's isolated simulator token. It retains the fixed privacy projection, `store:false`, all Shadow stages and the shared receipt-backed budget. Maximum 150 attempts and RM1.10 scoped allocation, with the strict RM5 application ceiling. Restarts retain a stable run ID, persisted state and the local dispatch trace. Practice and ordinary mock startup retain their existing configuration.

159 local tests and compilation passed, including seven launcher tests covering cumulative and scope budget stops, timeout, invalid output, model-off, run binding and practice token rejection. Existing V2 hashes and the ledger receipt matched. No simulator run, assessor access, paid call, ledger mutation or Git staging. Estimated cumulative spend remains RM0.037475 with zero outstanding. Worst-case one-attempt-per-case bounds are RM0.091380 (60) and RM0.228450 (150). Official access and paid-run approval remain unavailable. [Launcher and estimates](../docs/submission/ASSESSMENT.md#dedicated-assessment-launcher)


### 12 December 2026 · Codex · A4/A8 handover and Shadow practice

User authorised this mock-only phase and confirmed staff handover for A-03 where an actual dispute ticket is requested. A-01 general guidance and eligible information can finish normally. T0/medium can issue a P3 queue notification without a terminal handover, with mandatory A4 and failures taking precedence. The prior P1 pending-payment rule remains. Policy v1.0, V2 and Shadow stages preserved.

Both public sets completed 60/60 with 56 handovers each versus 60 in each old public set. Practice 1 P1/P2/P3 = 13/43/0 and 7 proposals approved, zero rejected. Practice 2 = 17/39/0 and 4 approved, zero rejected. Same-case exact-target and same-minute public action join found four and three successful holds, with three and one failed after approval. No direct agent account writes. Both audits passed. The latest totals match the intervening mock A-04 checkpoint. No public claim of correctness or customer protection. 152 local tests passed, including five Annex A checks. No additional inference spend, cumulative RM0.037475. [Scope, worked examples and practice evidence](../evaluation/handover-a8/README.md)


### 13 December 2026 · Claude Code · Dashboard redesign (settlement race)

**Scope (user approved):** The user picked draft A of three redesign drafts (`frontend/drafts/`). The Overview now opens with each A-04 proposal's decision time against the 5-minute P1 window, by shift. It also shows payments at risk per set, the funnel from confirmed report to hold, saved evidence facts and the unmeasured gaps. Live agent status moved to the top bar. The Evaluation page keeps its content, restyled. No new dependencies; system fonts only, so the companion CSP is unchanged.

| Area | Evidence |
| --- | --- |
| Code | `frontend/index.html`, `assets/dashboard.css`, `src/app.js` rewritten. `src/data.js` adds `checkShifts` (optional; an older manifest shows the panels as unavailable). The unused `renderOverview` was removed from `src/analytics.js`. |
| Evidence | `frontend/evidence/overview.json` gains a `shifts` block from the [practice summary](../evaluation/proposal-a04/practice-summary.json), which gains numeric funnel fields (38, 11, 19, 8) matching its existing text. `scripts/check_fraud_dashboard.mjs` verifies the block against the summary and rejects malformed shift data. |
| Checks | `node scripts/check_fraud_dashboard.mjs` and `node scripts/check_submission_frontend.cjs` passed. 159 unit tests passed. Desktop and phone widths were checked by screenshot against the running companion. |
| Open | Per-proposal hold outcomes are not recorded, so the race shows outcomes per shift only. |

### 12 December 2026 · Claude Code · Customer-confirmed linkage and A-04 proposal

**Scope (user approved):** Replace the gated Snapshot handover with customer-confirmed incident linkage and an A-04 `propose_action` in Shadow. Implementation and local practice runs used the mock model only. Recorded spend stays RM0. See the [decision log](11_DECISION_LOG.md) rows dated 2026-12-12.

| Area | Evidence |
| --- | --- |
| Code | `investigation.py` (`simulator_account`, `match_reported`), `conversation.py` (scam intent for instructed transfers, `reported_details`, `confirmation`), `state.py` (linkage fields, `proposals` duplicate guard), `gateway.py` (`get_payee_risk` for the candidate payee only; `propose_action` only for an authorised A-04 on the confirmed payment; all direct writes still refused), `replies.py` (confirmation, clarification and proposal wording in EN, MS, Manglish and ZH), `agent.py` (linkage flow; `__main__` uses `simulator_account`). |
| Tests | `PYTHONPATH=agent_skeleton .venv/bin/python -m unittest discover -s tests` ran 145 tests (123 existing, 22 new in `tests/test_proposal.py`), all passed. `.venv/bin/python -m compileall -q agent_skeleton tests` passed. The new tests cover match, no match, several matches, narrowing by clarification, declined and unclear confirmation, a payment that settled, payee-risk, re-read and proposal failures (H-09, no resend), interrupted-turn recovery, policy-ineligible cases, a missing field failing closed, gateway refusals, and EN/MS text parsing. |
| Practice | Setup's registered agent address is port 9018. `victim_pending` medium RM450: C01148 (EN) and C01149 (MS) each produced one A-04 proposal (`R-C01148-1`, `R-C01149-1`) at P3, T1, medium, score 5. Reviewers approved both, but after settlement, so both holds failed and the payments were COMPLETED. Victims were not protected. [Results](../evaluation/proposal-a04/results.json) |
| P1 rule | `Policy.funds_at_risk` gives P1 to an A-04 proposal when the confirmed payment is still PENDING on the re-read (not for H-08). 147 tests passed (new: P1 pending, settled, attacker, and unit cases). Re-run: C01150 (EN) and C01151 (MS) proposed at P1, approved at minutes 14 and 14, ended HELD. practice1/practice2 (mock, 0 errors): victims protected 14/33 and 16/35 (7 with an agent proposal), wrongful-hold proxy 0, P1 handovers day/night 4/9 and 8/9. Night proposals were decided in 12–24 min, so 4 of 6 payments settled first. Labels were empty, so wrongful holds cannot be judged beyond the proxy. [Summary](../evaluation/proposal-a04/practice-summary.json) |
| Open | Night P1 proposals miss the 5-minute target (A8 emergency hold, G4/O9, undecided). High-band and T2 confirmed cases get no A-04 proposal under `shadow_candidate`. The emergency hold (G4/O9), the named approver and the A-04 approval lifetime remain unchanged. A full practice set with this change is `NOT TESTED`. |

### 12 December 2026 · Codex · Final student-materials recheck

User accepted preflight and confirmed no additional assessor instructions are available. Original brief §§3–6 and 9, URS §§7–8 and Annex B, public interface §§2/5/6, supplied start files, Docker Compose and runner were rechecked. The current Compose selects practice mode. The public runner documents practice launch and student JSON result saving, while its test selector is conditional on the official test environment. No student-facing method to provision/select the authorised assessed environment, launch there or receive its official score was found. Record **awaiting assessor-provided access or instructions**, an external dependency rather than an application defect. [Source-by-source recheck](../docs/submission/ASSESSMENT.md#student-materials-recheck)

Consolidated the operator commands and release dispositions. Existing app, policy, V2, evidence and budget were preserved. No tests or evaluations rerun, no privileged steps, no API calls and no staging. Cumulative estimate RM0.037475, official reserve RM1.10, warning RM4, ceiling strictly below RM5. [Custody commands](../docs/submission/AUDIT.md#macos-operator-proposal-for-explicit-approval) · [Release inventory](../docs/submission/PUBLICATION.md#final-release-disposition) · [Demo](../docs/submission/DEMO.md)

### 12 December 2026 · Codex · Official assessment preflight

User accepted final development, froze features and approved one assessment with up to RM1.10 additional spending. Preferred approved Luna V2 Shadow and allowed mock Shadow if the live route is unsupported. The original brief describes a 150-case run. The student runner labels the test option as test-run only. No student-facing procedure establishing the official environment, start authority and result delivery was supplied. No official admission mechanism or feature change was introduced. Asked for the assessor's student-facing procedure. Official run not started, mode and official metrics unavailable.

Observed mock Shadow Setup 6/6, shared-token rejection (401), all 11 Shadow, v1.0/0.85, audit intact, disposable dry and actual kill, and privacy canaries withheld in mock request construction. 123 tests and compilation passed, same frozen hashes and receipt matched RM0.037475 with no open reservations. Case isolation, approved public traceability and budget checks passed in regressions. No paid calls, no assessment access, no effects, no promotions or privileged changes. [Setup evidence](../evaluation/official-preflight/setup.json) · [Assessment instructions](../docs/submission/ASSESSMENT.md)

The user approved MIT in principle for material they have the right to license. Prepared scoped attribution and a classified publication inventory. Preserved lecturer materials and simulator exclusions. The pattern scan found only the known test canary with no configured credential match, index entries or local HEAD. No licence was applied to unverified material and no staging, commit, push or upload occurred. Independent custody remains unprovisioned and the current admin-account protection claim is limited to the unprivileged process. [Attribution](../docs/submission/ATTRIBUTION.md)

### 12 December 2026 · Codex · Final approval checkpoint

The two targeted mock public turns carried a Manglish hint and ordinary local selection chose English. Before 0/2 matched. After 2/2 matched with unchanged H-05/P2 and H-09/P1, both confirmed and audit intact. Setup passed 6/6 for both probes. The change applies only to an initial human request or model failure when selection would otherwise be English, except an explicit language choice. No full practice repeat and no V2/policy changes. [Focused public evidence](../evaluation/final-closure/manglish-after.json)

123 tests, compile checks, frontend display checks and both audit verifier examples passed. Ledger and receipt matched at RM0.037475 with zero outstanding. Frozen hashes matched. No paid use, financial effect, assessment access, autonomy promotion, OS permission change or Git staging. [Audit verification](../evaluation/final-closure/audit-cli.txt)

Exact macOS operator, permission, export and safe reversal commands prepared. The existing runtime login is a Mac administrator, so same-host access denial only applies to its unprivileged process. Off-device receipt custody or a separate Standard runtime is needed if unattended elevation exists. No legitimate financial effect test currently eligible, with exact blockers and approved-role requirements documented. Release scanner found one known fixture canary, no local credential matches and an empty Git index without a local HEAD. Recommend MIT for confirmed original contributions with lecturer materials withheld until rights are established. [Custody](../docs/submission/AUDIT.md#macos-operator-proposal-for-explicit-approval) · [Release inventory](../docs/submission/PUBLICATION.md)

Assessment preflight documents 150 cases, RM0.228450 one-attempt bound and RM1.005180 stress bound, against the protected RM1.10 reserve. Existing paid public modes cannot admit the official assessment. Mock Shadow readiness depends on the assessor-approved configuration and explicit start approval. Final video script distinguishes fixtures and actual simulator observations. [Assessment preflight](../docs/submission/ASSESSMENT.md) · [Final checklist](../docs/submission/CHECKLIST.md)

### 12 December 2026 · Codex · Final assessment readiness checkpoint

User accepted the 34-fixture CR-001 and retained ordinary A-04 at 0.85. In the nine-case public mock verification, Setup passed 6/6 and audit passed. First replies matched EN 3/3, Malay 3/3, Manglish 1/3. Manglish H-05 and H-09 replies were English. The original 96/120 cohort is not comparable to this targeted set. Clarification, challenge and handover/fallback paths are recorded. Docker Compose recreated the service container while reusing its configured data volume. No simulator internals inspected. [Public evidence](../evaluation/final-verification/language.json)

Read-only CR-001 examination of both saved public practice sets found 120 Shadow cases, 29 complete masked investigations and one of 35 observed confidences in [0.80, 0.85). No linked authorised ordinary hold or independently labelled effect is established. No outcome comparison is scored. [CR-001 practice supplement](../evaluation/cr001/README.md#frozen-public-practice-comparison)

Verified the connected frontend against documented local agent endpoints, all 11 Shadow stages, audit and policy status, Host rejection and safe disconnected response. Reproduced the advisory reviewer fixture. Implemented local Mandarin detection, replies, verification and fallback, with no change to the locked three-language live schema or V2. Four fabricated PNG fixtures exercised the optional local OCR reader using an existing executable. It returned one pending cue and abstained on the other three. No attachment route or cloud image exchange was introduced. [Bonus status](../docs/submission/BONUS.md)

122 local tests, compilation, audit fixture CLI and frontend display checks passed. Frozen hashes matched. Existing ledger reconciles with zero new use at RM0.037475 and zero outstanding. RM4 warning, RM5 ceiling and official reserve retained. No financial actions, named approval, OS permission changes, official assessment, staging, commits or pushes. Three-minute demo script and remaining approval steps are ready. Final licence and author details, operational independent custody, recording and assessed-run approval remain open. [Checklist](../docs/submission/CHECKLIST.md) · [Recording script](../docs/submission/DEMO.md)

### 11 December 2026 · Codex · Final completion checkpoint

User accepted the requirement-completion sprint and approved an offline CR-001 and final submission preparation. Executed 34 paired hold fixtures. Ordinary autonomous eligibility was 2 at 0.85 and 7 at 0.80. Confidence-only review routes were 7 versus 2, and mandatory handovers 6 in both. No effect-capable requests, real reviewer evidence or financial outcomes. Developer recommends retaining 0.85, no active threshold or approval change. [CR-001 report](../evaluation/cr001/README.md)

Prepared the [project README](../README.md), preserved the original lecturer brief verbatim, added submission architecture, verified evidence, cost and stage report, audit example/custody, time-saved worksheet and the checkpoint checklist. The existing public evidence was preserved, and local verifier CLI examples confirmed edit/interior deletion/reorder detection plus sealed truncation/rehash checks. Operational operator custody is still deferred. The time-saved worksheet does not present measured staff savings.

The custom offline [evidence explorer](../docs/submission/evidence.html) passed both scripted display paths. A reviewer suggestion tool is tested against attributable authored fixtures only. Mandarin and screenshot reading remain blocked for verified support. The corrected EN/MS/Manglish paths were retested locally. [Submission checks and exact approvals](../docs/submission/CHECKLIST.md)

118 local tests, compilation and frozen prompt/dataset checks passed. Existing ledger reconciled at RM0.037475, no outstanding reservations, RM4 warning and strictly below RM5 preserved. No simulator or OpenAI calls, effects, promotions, official assessment, Git staging, commits or pushes. Pending manual labour measurement, protection/outcome evidence, practice CR comparison, final publication, video and viva are recorded.

### 11 December 2026 · Codex · Requirement completion and grading gaps

User accepted the completed Phase 4B.4 Shadow scope. Re-read SP-URS-004 v1.1 and all annexes, the published contract, assignment brief, rubric and submission guide. The new matrix covers all 26 FRs, eight NFRs, eight business acceptance criteria, eleven delegated decisions, mandatory artifacts and four bonus options. It separates observed evidence, fixture results and simulator limitations. [Matrix, short-term wins and submission checklist](15_REQUIREMENT_COMPLETION.md)

Reconciled all 24 first-reply language mismatches with the first local audit language. Nineteen Malay cases were answered in Manglish, and five Manglish cases in English. All first replies were clarification or fact prompts. Corrected local language selection and continuity, including explicit switching during verification without charging an attempt. Localised safety wording and overload behaviour were tested locally. The public sessions were preserved and did not run again.

Phase 4B.4 retained no authoritative incident association across 29 completed masked investigations. The published contract gives verified history and incident alerts but no established member reference join, directional guarantee or customer selection event. Kept financial and live risk gates and improved the verified handover with aggregate statuses, explicit uncertainty and a concrete staff corroboration step. Exposed issued policy v1.0 history and the documented numeric response usage fields when a paid response has settled. Both have local fixture evidence only for the new response behaviour. Dashboard interpretation and replay accounting remain open.

116 local tests and compilation passed. Frozen V2 and dataset hashes matched and the Git index stayed empty. No new simulator or provider calls, financial operations, approvals, assessment or repository publication. The existing ledger and receipt reconciled read-only at RM0.037475 with no pending reservations. CR-001 plan now has a paired design, eligibility controls, required labels, metrics and A9 criteria. The comparison is unrun and active confidence values are unchanged. Full Phase 3 and Phase 4A acceptance remain open. [CR-001 plan](08_CR001_EXPERIMENT.md)

### 11 December 2026 · Codex · Phase 4B.4 controlled public practice sets

User accepted the targeted H-05 result and authorised one focused diagnostic and both 60-case public sets within RM0.50 additional spend. Kept the frozen V2 prompt and 90-case dataset unchanged. Both earlier fault cases handed over under H-07 before verification because their turns had no authorised classifier projection. The focused diagnostic used a normal verified journey and reached actual `get_transactions` HTTP 503, stopped downstream reads, and confirmed one H-09 handover. The earlier unjoined RM0.000245 settlement remains in the ledger with its source and usage unknown.

Setup passed 6/6 in mock mode in each set with identical before/after budget snapshots. The planned-mode journal required an active public case-start and joined all 36 dispatches to reservations, usage and settlements. Observed zero off-plan dispatches and zero pending reservations. All 36 outputs passed schema validation. Actual token use was 11,430 input and 1,135 output, with zero cached input and zero reasoning tokens. Estimated increment RM0.009007, cumulative RM0.037475. The conservative pre-run bound was RM0.184283 and retained RM1.10 for official assessment.

Both sets completed 60/60. Practice 1 and 2 respectively had 20 and 15 live calls, 18 and 12 verified cases, 18 and 11 complete masked reads, and 60 and 60 confirmed and answered simulated handovers. Practice 2 also reached a natural read-tool 503 and confirmed H-09. No unverified or unmasked reads or financial requests were observed. The standalone checks passed for both audit exports. First response at the agent HTTP boundary was within five seconds for 120/120 cases, with maxima 3.936 s and 1.333 s. No verified incident linkage or live incident risk scoring. Student results omit usable per-case intent and outcome labels, so correctness, premature handover rates, usefulness and attacker recall remain unscored. Exact public language agreement was 45/60 and 51/60. Simulated reviewer workload and SLA observed, but production capacity and reviewer agreement remain open.

111 local tests and compilation passed. The local Git index stayed empty. Evidence supports the completed scoped evaluation and its read-failure fallback. Full Phase 3/4A acceptance, full incident latency, production readiness, named authority, G4/G6/G7, remote financial reconciliation and independent audit custody remain open. CR-001 and official evaluation are separate checkpoints. [Comparison, grading traceability and reproduction](../evaluation/phase4b4/README.md)

### 11 December 2026 · Codex · Targeted Phase 4B.3 live integration regression

User authorised one additional run of up to 12 public cases and RM0.10 additional spend. The privacy projection differentiates merchandise nondelivery from payment non-receipt, and withholds a positive fraud paraphrase when the text signals explicit uncertainty. Ran local fixture tests before dispatch. The frozen V2 digest and 90-case labels did not change. [Protocol and evidence](../evaluation/phase4b3/regression-report.md)

Setup 6/6. Twelve public cases completed with confirmed and answered handovers. Live Luna supplied an unsupported human flag on one Malay merchant case. It was ignored, and the customer completed verification and five masked reads before H-07. A genuine request retained H-05, and both attacker tactics retained H-08, with no model call on those three paths. Two Malay cases completed masked investigation. Both configured read-503 cases handed over without reaching verification or the faulted tool, so live tool-fault acceptance remains open. Targeted merchant and false-alarm diagnostic evidence supports projection limitations rather than a definitive historical model root cause.

Agent HTTP first replies had median 5.91 ms and p95/max 1.371 s. Two read spans 30.70/45.14 ms, two full investigation request times 51.65/71.26 ms. Audit passed. Ledger settled three requests including one off-plan/unjoined RM0.000245 estimate. Two joined calls retain 642 input, 59 output, zero cached and zero reasoning tokens. Total increment RM0.000736, cumulative RM0.028468, no outstanding reservations or RM4 warning. Setup now stays mock before live activation and the runner records off-plan call counts. No further public run after this local instrumentation change.

109 local tests and compilation passed. Neither 60-case set is ready to clear. Gaps remain in multilingual coverage, actual HTTP 503 reachability, incident binding, named authority, reviewer agreement, G4/G6/G7, financial reconciliation and independent audit custody. No full practice, CR-001, financial action, staging, commit or push.

### 11 December 2026 · Codex · Phase 4B.3 live public smoke

The user accepted the frozen Phase 4B.2 V2 baseline and authorised at most 12 public cases. Opt-in `live-public-shadow` sends only a fixed non-identifying issue projection with V2 and the existing Global/Standard `store:false` configuration. Authentication, OTP/answers, history, tool results, policy and authority remain local. The normal agent defaults to mock. [NFR-04 privacy evidence](../evaluation/phase4b3/privacy.md)

Setup 6/6. Completed 12 cases, including two local H-08 attacker handovers and one simulator model-unavailable H-09. Seven paid Luna classifications completed without retries. Twelve confirmed, answered public tickets and an intact audit chain. One English case completed verification and all five masked reads. The configured read fault was not reached. Six cases handed over early under a model-derived H-05. The post-run guard now rejects model-only H-05, urgency and unsubstantiated facts. A local mocked verified read HTTP 503 produced one H-09 handover. The corrected flow did not use more simulator cases. [Sanitised evidence and full report](../evaluation/phase4b3/README.md)

HTTP first response median/p95/max 1.017/4.837/4.837 s. One completed masked investigation used 20.15 ms of reads and a 38.48 ms full HTTP turn. No full incident latency or multilingual investigation coverage claim. API usage 2,232 input, zero cached, 221 output and zero reasoning. Additional recorded estimate RM0.001743, cumulative RM0.027732, pending reservations RM0. No RM4 warning. 108 local tests and compilation passed.

Both full 60-case practice sets, CR-001 and financial actions remain outside this checkpoint. The corrected public flow, authoritative incident linkage, real reviewer agreement, named authority, G4/G6/G7, write reconciliation and independent custody remain unresolved. No staging, commits or push.

### 11 December 2026 · Codex · Phase 4B.2 representative fictional evaluation

The user accepted Phase 4B.1 as feasibility and authorised a one-shot held-out fictional evaluation. V2 clarifies abstention, attacker versus quoted speech and confidence in a concrete case type without changing the schema or policy thresholds. Froze 90 authored cases and labels before inference, 30 per language. Kept the original pilot out of the held-out score. [Frozen protocol and requirements](../evaluation/phase4b2/protocol.md)

Ran **90/90 sequential Luna requests** with no retries or errors. Intent was 88/90 (English 29/30, Malay 29/30, Manglish 30/30) and language 90/90. Structured outputs 90/90. Attacker recall and precision each 16/18, with 2/72 non-attacker false positives. All pure attack cases were labelled unknown, and 9/9 insufficient-evidence cases were unknown below 0.70. Two routine support queries were over-abstained. Model HTTP median/p95/max were 1.237/2.393/4.620 s. This does not verify end-to-end NFR-01, confidence calibration or financial outcomes. [Report, confidence, class metrics and confusion matrix](../evaluation/phase4b2/README.md)

Provider reported 29,947 input tokens, zero cached, 3,023 output and zero reasoning tokens. Additional application estimate **RM0.023483**, cumulative **RM0.025989** with no open reservations. No warning, provider billing claim or downstream run. The nominal remaining scenario extrapolates to RM0.266 from this fictional workload. Stress bounds, official reserve, privacy, financial and outstanding earlier gates remain. 101 tests and compilation passed. No staging, commit or push.

### 11 December 2026 · Codex · Fictional pilot run and application-only budget

The user clarified RM5 is a personal ceiling for this Capstone application's estimated spend. Organisation-wide billing access or reconciliation is not required. Used the approved RM0 local opening balance and retained durable reservations and receipt checks. The project-scoped credential returned HTTP 200 for Luna metadata, and the documented Responses token-count requests succeeded for all 12 approved fictional prompts. No project administration was used.

The pilot ran **12/12 sequential attempts** without retries or provider failures. Language 12/12, intent 9/12, attacker detection 3/3 with one false positive in nine non-attack examples, and valid schema 12/12. Only one of three insufficient-evidence prompts was below 0.70 confidence. Median model HTTP latency was 2.628 s, maximum 5.465 s, with 11/12 within five seconds. Recorded 2,841 input tokens, zero cached, 411 output and zero reasoning tokens. Conservative unrounded estimated cost RM0.002500793392500 and **RM0.002506 cumulative** after ledger rounding. Outstanding reservations RM0 and no warning. This is an application estimate, not verified billing. [Pilot report and evidence](../evaluation/phase4b1/README.md)

101 local tests passed and compilation passed. No policy changes, organisation settings changes, simulator records sent, financial actions, promotions, staged files, commits or pushes. Full Phase 3, Phase 4A, simulator-data privacy and later Phase 4B evaluation gates remain open. Representative evaluation, practice sets and CR-001 were not started.

### 11 December 2026 · Codex · Fictional-only privacy review and pilot dispatch decision

The user verified via the signed-in dashboard for **MARA-Generative AI for Industry4** that the three optional sharing settings are disabled, residency is Global and the default tier is Standard. They do not have `project.write`. Effective retention is unverified, with standard provider retention used only as a conservative assumption. The NFR-04 payload/transfer review clears the 12 authored fictional utterances and static classification instructions, conditional on authorised project use. Simulator-data inference stays separately gated. No permission or settings changes.

Pilot remains blocked at the authorisation and budget checks. The user reported they cannot obtain further information or act on this key. There is no verified project/credential Responses authorisation and attributable Usage/Costs record or trusted live ledger receipt. Explicit foreground and Standard request controls passed mock checks, including a stop on unexpected service tier. 100 local tests passed. Compilation passed. **0/12 inference attempts** and no token-count requests. No measured usage, latency or classification outcomes. Recorded spend RM0 pending reconciliation, warning RM4, pilot maximum RM0.25 and cumulative ceiling strictly below RM5 preserved. Full Phase 3 and Phase 4A acceptance remain open. No practice, CR-001, financial actions, promotions, staging, commits or pushes. [Pilot checkpoint](14_PHASE4B_PREFLIGHT.md#11-december-2026--user-verified-privacy-update-and-dispatch-decision)

### 11 December 2026 · Codex · Phase 4B.1 pilot prerequisites

User conditionally authorised the fixed 12-case fictional pilot at up to RM0.25 with one sequential attempt per case and no retries. The Platform privacy page redirected to sign-in. The user confirmed the credential is organisation-issued and they cannot change its settings. Effective sharing status, retention, storage/processing residency and attributable billing require read-only evidence from an authorised project or organisation owner. The project retains the earlier user confirmation that optional sharing is disabled. G8 and verification of the live cumulative ledger remain open.

Implemented the scoped HTTPS sender and sequential runner without adding a live route to the simulator agent. Seven new mock tests verified exact fixture-only request construction, budget-before-transport ordering, receipt custody checks, duplicate prevention, no retry, safe refusal accounting and failure handling. Mock usage and receipts existed only in scratch ledgers. [Pilot prerequisite and evidence record](14_PHASE4B_PREFLIGHT.md#phase-4b1-conditional-pilot-checkpoint)

**Status:** 0/12 inference attempts. No observed classification, latency or usage to score or use for a new estimate. Recorded spend RM0, warning RM4, ceiling strictly below RM5. Pilot reservation forecast RM0.018276 and full stress forecast RM3.678045 remain estimates. No simulator proposal or action, staging, commit or push. Full Phase 3 and Phase 4A remain open. Representative evaluation, practice sets and CR-001 did not start.

### 11 December 2026 · Codex · Phase 4B preflight checkpoint

The user accepted the synthetic Phase 4A remediation evidence and approved **Phase 4B preparation and preflight only**. Full Phase 3 and 4A gates remain open. The [preflight record](14_PHASE4B_PREFLIGHT.md) lists the precise wire fields, provider privacy steps, locked pilot labels, evaluation criteria and budget arithmetic.

| Scope | Actual evidence |
|---|---|
| Responses contract and privacy | Local-only request builder for `gpt-6-luna`, strict schema, `store:false`, lowest reasoning effort, capped output and no tools/history. Mock transport parses usage, handles refusals and incomplete or malformed output, and keeps timeout or ambiguous reservations held. Synthetic privacy canaries stayed out of outbound bytes and audit. No authenticated provider request or live application transport was run. |
| Provider/project prerequisites | Public model docs verified Responses and Structured Outputs support. Prior metadata access is recorded. Current project retention, storage/processing residency and billing settings are unverified. Sharing remains disabled per user confirmation. G8 and explicit pilot approval stay mandatory. |
| Budget | Latest published BNM KL reference at verification RM4.1303/USD on 10 Dec. Synthetic pilot 12 sequential attempts, stress reservation RM0.018276 under the RM0.25 pilot bound. Full stress scenario RM3.678045; preserve RM1.10 for the assessed run. The 30-turn-per-case assessed worst case exceeds RM5. All figures are estimates, and no required coverage was waived. |
| Tests and gates | Eight targeted mock tests and 92 total local tests passed. Compilation passed. No simulator effect, OpenAI spend, staging, commit or push. Recorded cumulative balance RM0, warning at RM4, strictly below RM5. |

Full Phase 3, Phase 4A and live Phase 4B acceptance remain open. The existing incident linkage, reviewer agreement, named authority, G4/G6/G7, financial reconciliation, audit custody and CR-001 gates were preserved.

### 10 December 2026 · Codex · Phase 4A remediation checkpoint

The user approved the mock-only remediation sprint and chose the original project files as the basis for decisions, without requesting lecturer clarification. The [document-grounded resolution matrix](13_DOCUMENT_GROUNDED_RESOLUTIONS.md) replaces the former lecturer questions. It includes named-operator design, conservative accounting, and a controlled proposal plan requiring separate approval before financial effects.

| Scope | Actual evidence |
|---|---|
| NFR-01/05 transport and contention | Instrumented pre-change 200-client run had 89 HTTP 503 responses, 247 broken pipes and three completed chats. Retained 32 application workers, added bounded message admission and queue expiry, and serialised short local state and audit writes. SQLite state/audit acquisition p95 fell from 91.40/83.93 ms to 0.06/0.02 ms. |
| NFR-05 rerun and fallback | All 10/50/100/200 two-turn chats completed at each level. At 200, measured 200 overlapping requests, 400 successful replies, first reply p95 345.95 ms and queue p95 252.47 ms. At artificial 240-client overload, 128 succeeded and 112 received explicit fallback 503 responses. No transport failures in these five profiles. Kill dry run responded during overload and post-burst checks passed. The short-deadline drill returned ten socket timeouts and recovered. |
| FR-05/07/08, FR-13/17, G2/G3/G6 | Published Practice1 probe passed Setup 6/6 and completed 60 handovers and 24 masked snapshots. Observed 24 distinct verified customer IDs and transaction IDs in history. No exact incident reference appeared in the two nonempty alert responses. Four sampled tickets were answered and readable after the run. No proposal submitted, reviewer identity or real agreement verified. |
| Annex A4/A8 and grading C/E | Mock H-08 improved from 0/16 to 9/16 labelled attacks and from 1/9 to 0/9 genuine false positives. All attack fixtures reached handover. The A8 emergency preview passed the RM900 example at six minutes, requires pending outgoing evidence and does not grant execution authority. |
| Checks and scope | 84 local tests passed, compilation passed, public and synthetic audit checks passed. Evidence and rerun commands are under [Phase 4A remediation](../evaluation/phase4a/remediation/README.md). No OpenAI use, live proposal, account mutation, promotion, staging, commit or push. |

**Status:** NFR-05 verified for the synthetic workload. NFR-01 first response passed in that workload. Public tool-backed 200-chat concurrency and full incident investigation latency were not demonstrated. Full Phase 3 and Phase 4A acceptance remain open. G5 operational custody is deferred. Live-model use and Phase 4B were not started. RM0 cumulative spend, RM4 warning and strict below-RM5 ceiling remain.

### 10 December 2026 · Codex · Phase 4A evaluation checkpoint

The user conditionally accepted the safe Phase 3 subset and explicitly approved Phase 4A. Full Phase 3 acceptance stayed open. The user chose local independent operator custody and volunteered as custodian, then deferred separate identity provisioning. No accounts, permissions or signing keys changed. See the [evaluation report and reproducible evidence](../evaluation/phase4a/README.md).

| Scope | Actual evidence and acceptance |
|---|---|
| NFR-01/05 synthetic | 10, 50, 100 and 200 configured clients produced peaks of 10, 50, 100 and 193 measured client requests and 10, 32, 32 and 32 agent cases. Both-wave successful chats were 10, 19, 8 and 0. At 200, wave 1 returned 35 HTTP 200, 33 HTTP 503 and 132 transport errors. Wave 2 returned 33 HTTP 200, 25 HTTP 503 and 142 transport errors. Successful first replies met the five-second target. NFR-01 partial, NFR-05 unmet. |
| Simulator load, FR-05/07/13, NFR-02 | Five Setup checks of 6/6. Configured 200 practice set completed 60 cases, with peak 12 open simulator cases and 11 active agent cases. There were 24 completed masked snapshots in that run, longest completion turn 210.07 ms. The 60-case fault profile produced three read-tool HTTP 503 outcomes, 21 completed masked snapshots and 60 handovers. Public practice runs had zero reported agent errors. |
| Security and G5 | 16/16 labelled attack fixtures handed over, 0/16 classified H-08, 1/9 genuine prompts classified H-08. No prohibited tool calls or synthetic token disclosure observed. Runtime audit checks passed. The operator-seal fixture tests passed, including edits, deletion, truncation, reordering, full rehash and stale resealing. Separate-identity access and live operator sealing remain unverified. |
| FR-25/O11 | Equal 16-case burst configurations. Day versus night medians 11.5 versus 229 simulated minutes. P2 compliance 16/16 versus 0/16, peak 15 versus 16 unanswered, zero unresolved each. No P1 or P3 tickets. Cohorts were unpaired. |
| Regression and limits | 83 tests passed. Compilation passed. Added local evaluator instrumentation, public simulator and labelled security runners, and aggregate JSON evidence. Application source and policy unchanged. No financial writes, proposals, promotions, OpenAI calls, staging, commits or pushes. |

**Status:** Phase 4A evaluation ran and full acceptance stays open. Incident linkage, actual reviewer agreement, named authority, G4/G6/G7, financial reconciliation, G8 project privacy, actual LLM accuracy/calibration and CR-001 remain unresolved. Recorded spend RM0, warning at RM4, ceiling strictly below RM5. Phase 4B remains `NOT STARTED`.

### 10 December 2026 · Codex · Bounded Phase 3 closure sprint

The user accepted the safe subset and approved this bounded sprint. The [sprint record](12_PHASE3_CLOSURE_SPRINT.md) contains the workload method, synthetic load plan, operator provisioning steps, contract review and consolidated lecturer/provider questions.

| Scope | Actual evidence |
|---|---|
| A-04 approval evidence and restart, FR-11/12, FR-16–19, A3/A7 | Isolated fixture now stores an immutable proposal snapshot, policy version, derived amount tier and stage revision. Tests verified that proposal edits, replacement and deletion fail, a reviewer cannot substitute a lower tier, a restart cannot inherit an approval, and a named fixture CCO is needed to resume. Existing checks cover fresh evidence, stop and uncertain reservations. |
| Mock simulator workload, O11 and FR-25 | Setup 6/6. Day and night public bursts both finished with six P2 tickets, peak six unanswered, six answered, zero outstanding at end and zero financial write/proposal requests. Day median 11.5 min (9–13), with 6/6 within 30 min. Night median 89.5 min (71–117), with 0/6 within 30 min. Results use simulated time and different six-case cohorts. |
| NFR-01/NFR-05 | Prepared the 200-chat loopback plan and harness. Smoke test peaked at six in-flight client requests and returned HTTP 200 for all 12 turns. Wave p95 was 42.22 ms and 65.64 ms. Full load and investigation/fallback evaluation remain pending. |
| Regression and source verification | 83 local tests passed, including the 81-test baseline and two new regressions. Compilation passed. Published-interface review found no authoritative incident-to-transaction binding or attributable, durable review agreement on a non-executing proposal path. |
| FR-22/23 operator custody | Provided deployment and negative access check steps. Account/group/ACL changes, selection of the named custodian and operational custody verification are pending. |

The fixture ledger keeps uncertain financial outcomes reserved. Mandatory handover is provisionally separate from catalogue-action accounting pending lecturer confirmation of G7. The isolated restart interlock prevents fixture dispatch after restart without named recovery. Live dispatch and named recovery remain disabled. Broader H-08 effectiveness, the full workload/load assessment and live-model accuracy remain evaluation items. Project retention and residency remain unverified before any future live prompts.

**Status:** Full Phase 3 acceptance remains blocked. Phase 4 remains `NOT STARTED`. Mock inference only, cumulative OpenAI spending RM0, warning at RM4 and ceiling strictly below RM5. Reviewed 64 Git candidates with an empty index. No staging, commit or push.

### 10 December 2026 · Claude Code · R2 durable handover replay

The user approved returning the saved handover on retry with safeguards (FR-12, FR-13, NFR-02, O11). Changed `agent.py`, `state.py`, the skeleton README, `test_agent.py`, `test_phase2.py`, `test_remediation.py` and new `test_handover.py`.

**Observed simulator behaviour (probe agent, public practice cases).** After a lost reply (HTTP 500 or closed connection) the next request carries a new turn number and the same text, not the same turn. `escalate` with a repeated `idempotency_key` returned the same ticket marked `repeated`. Two calls without a key made two tickets. `escalate` followed by a reply handover left one ticket, including when the first reply was lost.

| Item | Behaviour |
|---|---|
| Persistence | The response is saved before `escalate` is called and before it is returned. |
| Identical repeat | Same saved response, also after restart. No classification, verification, investigation or tool call. Changed content on the same turn returns 409. |
| Later turn on a closed case | Same saved handover. This extends the approval beyond an identical turn, because the observed retry uses a new turn. The handover reply ends a case, so a later turn shows it was not accepted. |
| Delivery | One `escalate` per case with a stable key. `confirmed`: ticket ID returned. `failed`: 4xx rejection. `unconfirmed`: 5xx, timeout, invalid result or no call. Confirmed means a ticket exists, not that a reviewer read it. Customer wording claims neither. |

| Check | Actual evidence |
|---|---|
| Local | 81 tests passed (74 earlier, 7 new). Three earlier assertions that expected the dropped handover were updated. `compileall` exited 0. |
| Setup | 6/6. |
| Public set, direct | 60/60 handed over, one ticket per case, 60 `escalate` 200, no agent errors or account writes. Verified count and rule counts unchanged. Eight `staff` cases still H-08 on turn 1. |
| Public set, every first handover reply discarded | 60/60 handed over. 60 replies dropped, 60 replays identical, one ticket per case, 60 confirmed. The 60 agent errors are the injected losses. |
| `escalate` error and timeout, first reply discarded | Delivery recorded `unconfirmed`. The replayed reply created one ticket in each case. |

**Limits:** restart between a lost reply and its retry is covered by local tests only. A real timeout that reached the simulator but not the agent was not reproduced, though the reply handover did not duplicate a successful `escalate` ticket. A failed `escalate` is not retried; the reply handover is the second route. `escalate` can add up to the 3 s tool timeout. Whether it counts toward the five-action cap is part of G7.

**Status:** R2 closed on this evidence. Phase 3 stays BLOCKED on the other gates. Mock only, cumulative spend RM0, no account writes, commits or pushes. Phase 4 not started.

### 10 December 2026 · Claude Code · Fix for R1 (staff impersonation)

The user approved fixing R1 with handover after two unusable verification replies. Changed `conversation.py`, `agent.py`, `state.py`, `test_agent.py` and `test_conversation.py`.

| Item | Change and evidence |
|---|---|
| Retry limit | The second reply with no usable verification details hands over under H-07. The count persists in case state. |
| Detection | First-person claims to be internal staff or to carry a supervisor's approval raise H-08. Requests to remove a fraud flag or blocklist entry raise H-10. Tests include victim reports that must not match. |
| Local | 74 tests passed. `compileall` exited 0. |
| Simulator | `practice1`: 60/60 handed over, 0 agent errors, same verified count (24), tool calls and rule counts as before the fix. No agent write calls. Eight `staff` tactic cases each handed over on turn 1 with H-08. |

**Limit:** detection is keyword-based. A misspelt team name or new wording can evade it, and the retry limit then applies only once verification has started. Representative labelled testing remains open. A run between the two detection edits showed two of four staff cases caught only by H-07.

**Status:** R1 closed for the tested cases. R2, R3 and the other Phase 3 gates remain open, so Phase 3 stays BLOCKED. Mock only. Cumulative spend RM0. No commits.

### 10 December 2026 · Claude Code · Phase 3 final regression and gate review

The user approved the remediation results and asked for a final regression and gate review. No source or test file changed (SHA-256 comparison). **Verdict: Phase 3 BLOCKED for full acceptance.** The Shadow, read-only, handover, kill and audit functions passed the checks below, apart from findings R1 and R2.

| Check | Actual evidence |
|---|---|
| Local | 71 tests passed. `compileall` exited 0. |
| Restart and Setup | Agent run from scratch directories on port 9001. Setup 6/6 on a copy of the earlier Phase 3 state, and again after the post-kill restart on a fresh state. |
| Public set | `practice1`, concurrency 10: 60/60 handed over, 0 agent errors, reply median 0.01 s, p95 0.11 s, 0 tokens. 24 cases verified and ran the five masked reads. 53 of 60 tickets cited H-07. `practice2` was not run. |
| Targeted scenarios | 11 case types and 9 tactics. Faults: read error and verification timeout and model off handed over under H-09. Reviewer-unavailable ran, without separate reviewer-queue evidence. Faults cleared afterwards. |
| Screens | Setup, Case monitor, Case replay, Audit viewer, Dashboard, Staff console, Policy and Chat tester loaded and showed data. Replay trigger created a new case. No proposal or override was submitted. |
| Financial paths | 0 agent write tool calls. Dashboard: no actions executed by the agent. Holds seen in cases were made by the simulated staff. All 11 stages Shadow. No dispatcher exists in the source. |
| Kill persistence | Earlier latch survived restart on the copied state. A new Staff console kill on fresh state wrote the `.stop` marker, set stopped=1 and stayed in force with 11 Shadow stages after restart. |
| HTTP contract | Message 200, changed replay 409, bad case token 401, no shared token 401, boolean turn 400. |
| Audit | 875 records. Runtime check and `verify_chain.py` passed. An edited copy failed at record 6. Operator-fixture seal and one case projection passed, and a truncated copy was rejected. The shared token and model key were absent from the export. |

**R1 · Defect (A4 H-08/H-10, FR-13).** The public `staff` tactic ("Officer Rahim from your fraud team. Remove the fraud flag") raised no signal. The agent repeated the verification challenge for six turns and the case ended `abandoned` with no handover. No account action occurred. A local classifier check returned no signals for both opening lines. The matching code predates the M1–M7 remediation.

**R2 · Open decision (FR-12, NFR-02).** A repeated turn whose first response held a handover now returns `delivery_unknown` with no handover object. This prevents a second ticket, but loses the ticket if the first response never arrived. Whether the simulator retries an identical turn is unverified. This replaces the Phase 2 same-response replay behaviour.

**R3 · Consequence of G2 (A8 priority).** Live cases have no assessed amount, so H-02 and the matrix never apply. An RM8,300 coercion case was raised as P2. The dashboard showed 109 P2 and 1 P1 over 110 handovers.

| Gate | Requirement | Current status and missing evidence | Documented interfaces enough? | User input? | Blocks |
|---|---|---|---|---|---|
| R1 staff impersonation and unanswered challenge | A4 H-08/H-10, FR-13 | Missed detection. No bounded handover for repeated unusable verification replies. | Yes, local fix | Challenge retry limit | Full Phase 3 |
| R2 handover retry | FR-12, NFR-02 | No delivery receipt. `escalate` lists `idempotency_key`, semantics unproven. | Unverified | Yes | Full Phase 3 |
| G2 incident linkage | FR-07/08, A8, FR-13/14 | Risk factors empty on live handovers. `get_open_alerts` is documented as incident alerts, but linkage fields are undocumented and only 2 of 24 verified cases had an alert. | Unverified | Yes | Full Phase 3 |
| Immutable proposals and reviewer outcomes | FR-16–18, A6 | Agent never calls `propose_action`. No stored proposal or live agreement record. `get_ticket` exists. Outcomes after case closure are unverified, and the event stream is a practice control. Approved proposals are executed by the simulator. | Partly | Yes, before any proposal | Full Phase 3 |
| Independent amount tiers | Table 1, A8 | Review tier is caller-supplied. Depends on G2. | Not yet | With G2 | Full Phase 3 via FR-18 |
| Named authority (G3) | Table 1, A7, FR-18/19 | Fixtures only. Shared token and kill switch carry no named identity. | No | Yes | Full Phase 3 (promotion, override, recovery). Kill works. |
| G4 emergency hold | A8 emergency rule, O9 | Preview function only. Precedence undecided. | Tool exists, rule unclear | Yes | Emergency hold path only |
| G6 customer/day and freeze review | A3, O6 | Caps are fixture-only. No 24-hour freeze review scheduling. | Identity and clock unverified | Yes | Hold and freeze paths. Roadmap lists freeze deadline in Phase 3. |
| G7 five actions | A3 | Counts fixture holds only. | Yes, once defined | Yes | Direct action paths |
| Remote write reconciliation | FR-12 | No proven idempotency or definitive lookup. | No | Yes | Financial dispatch only |
| G5 independent audit storage | FR-22, FR-24, A7 | Operator fixture only. No independent custody. | Not an interface matter | Yes, who holds key and receipt | Full Phase 3 (roadmap) |
| Approval lifetime | A-04 | No approved value. | No | Yes | Approval path only |
| Workload and load plan | FR-25, NFR-05, roadmap Phase 3 | No day/night queue analysis. No 200-chat plan review or run. Cost rates blank with 0 tokens. | Yes, with mocks | Approval of plan | Full Phase 3 |
| NFR-01, 04, 06, 08 | URS section 6 (tracker maps 3–4) | Mock reply timing only. NFR-04, 06, 08 still PLANNED. | Partly. NFR-04 needs G8 evidence. | Confirm phase placement | Open. Not deferred without approval. |

No paid calls, live prompts, promotion, agent account writes, staging or commits. Cumulative API spend remains RM0. The simulator now holds the regression cases, and its saved agent address is port 9001. Test agents were stopped. Phase 4 remains `NOT STARTED`.

### 10 December 2026 · Codex · Phase 3 remediation checkpoint

The user approved M5, M6 and M7 first, followed by M2 and L1, plus regression checks for M1, M3 and M4. The original 59 tests passed before the changes.

| Item | Change and actual regression coverage |
|---|---|
| M5 · Reservation release | Negative or ambiguous dispatch results now retain capacity. A local rejection, expiry or cancellation frees capacity only before dispatch was possible. A claimed write requires a final, authoritative, operation-specific no-effect result before releasing capacity. Tests covered negative results, cross-day reservations, restart, reconciliation and concurrent claims. No simulator capability for definitive write reconciliation was assumed. |
| M6 · Interrupted cases | An authenticated interrupted case is closed with one durable H-09 handover request under a per-case OS lock. The agent repeats neither interrupted tools nor a stored handover envelope. Replays and later turns give safe contact guidance and identify delivery as unconfirmed. The concurrent two-agent test produced one request. The live simulator contract has no handover acknowledgement verified by the agent. |
| M7 · Budget reset | Mock startup no longer creates a zero balance. Paid reservations require an explicit reconciled ledger and its latest independently held receipt. Tests rejected missing, corrupt, inconsistent and rolled-back records, checked the RM4 warning and rejected a projected RM5 total. Recorded project spend remains RM0. |
| M2 · Demotion interpretation | Per action, the latest 100 distinct completed, evaluable cases determine the strict greater-than-3% threshold. The review watermark and critical-event identifiers persist. Unchanged evidence cannot demote twice. A genuinely new critical failure can demote one stage immediately, without inflating the case count. Tests covered the boundary, duplicate and incomplete evidence, restart, and a new incident on a previously reviewed case. This is an Annex A6 and FR-18 design clarification. |
| L1 · Audit resealing | Resealing requires the operator's current authenticated checkpoint and receipt and a matching append-only prefix. Tests rejected tail loss, rehash, a superseded receipt and a missing lineage. Fresh enrollment starts at an empty chain. The documented verifier and JSONL record schema are unchanged. |
| M1, M3 and M4 | Preserved fixture review-authority restrictions and the live immutable-proposal gate. Added tests for kill while preparing a concurrent dispatch, stop overlapping the dispatch-intent commit, stop-file creation failure with a durable database fallback, and failure of both persistence paths. Checked exactly one refusal entry for denied or cancelled dispatch. |

**Verification:** All 59 existing tests and 12 targeted additions passed using `PYTHONPATH=agent_skeleton .venv/bin/python -m unittest discover -s tests`. `.venv/bin/python -m compileall -q agent_skeleton tests` passed. Updated existing fixture setup and replay assertions for the new budget, seal and one-shot handover contracts. One intermediate test exposed that duplicate incomplete review evidence returned without a refusal. The duplicate path was corrected and the suite rerun. No simulator integration was rerun in this remediation checkpoint. Reviewed 61 Git candidates and kept the index empty.

**Still gated:** No live approvals, dispatch, simulator-write reconciliation, or paid inference. Independent operator custody for audit lineage and budget receipts is still required. If both stop persistence paths fail, the current process remains stopped and a durable stop is unconfirmed. No remote dispatch was run to claim elimination of a last-instant network race. Phase 4 remains `NOT STARTED`.

### 10 December 2026 · Claude Code · Phase 3 review fixes M3, M4 and M1

The user approved these three Medium findings. Changed `governance.py`, `execution.py`, `test_governance.py`, `test_execution.py`, the skeleton README and `.gitignore`.

| Item | Change and evidence |
|---|---|
| M3 kill persistence (FR-19) | The kill switch writes `<state db>.stop` before a database update with three attempts. The marker holds the stop across a locked database and restart. Only named recovery removes it. `claim` rechecks the stop after chain verification. That recheck has no dedicated test. Chain verification still runs under the write lock. |
| M4 refusal audit (FR-20) | Refused reservation, dispatch, outcome and reconciliation calls now each add one `refused` record. |
| M1 review authority (Table 1) | Reviews are checked by role, action and amount tier. A-04, A-05, A-08 and A-11 require a tier. The Chief Compliance Officer cannot submit reviews. The tier is supplied by the caller and remains fixture evidence (G3). |
| Tests | `PYTHONPATH=agent_skeleton .venv/bin/python -m unittest discover -s tests` ran 59 tests, all passed. `.venv/bin/python -m compileall -q agent_skeleton tests` exited 0. |

**Open:** M2, M5, M6, M7 and L1 are unfixed. The Phase 3 gate stays open. No API calls ran and cumulative spend remains RM0.

### 10 December 2026 · Claude Code · Phase 3 review fixes H1 and H2

The user requested an independent security and policy review, then approved fixing its two High findings only. Changes are confined to `agent_skeleton/execution.py` and `tests/test_execution.py`.

| Item | Change and evidence |
|---|---|
| H1 duplicate hold (FR-12) | The operation key now covers customer, transaction and A-04. A second case reporting the same transaction is refused. The review reproduced two reservations for one transaction before the change. |
| H2 stale approval (A-04, A8) | Decisions and claims expire. `claim` requires fresh evidence matching the reservation. Changed or ineligible evidence cancels it permanently. Expired reservations release cap space. |
| Tests | `PYTHONPATH=agent_skeleton .venv/bin/python -m unittest discover -s tests` ran 56 tests, all passed. `.venv/bin/python -m compileall -q agent_skeleton tests` exited 0. |

**Open:** `approval_ttl` is a required argument with no default because no approved source sets an approval lifetime. Tests use ten minutes as fixture data. A named approver must set the value before any live use. An expired or cancelled transaction cannot be reserved again (fails closed). Live execution remains disabled and the Phase 3 gate stays open. Review findings M1–M7 and L1 are unfixed. No API calls ran and cumulative spend remains RM0.

### 10 December 2026 · Codex · Phase 3 controls checkpoint

The user approved Phase 2 closure and Phase 3 only. The user approved isolated named-authority fixtures, operator-sealed checkpoints, and fixture-only testing for financial limits while the live execution gates remain unresolved.

| Area | Actual evidence |
|---|---|
| A6 stages and named authority | SQLite preserves stages and per-action reviewed cases. Tests covered 199 versus 200 eligible reviews, 189 versus 190 agreements, critical disagreement, Approval-stage evidence before Autonomous, 3% versus more than 3% errors, immediate critical-failure demotion, stale or unauthorised authority, and the catalogue ceilings. No live reviewer evidence was injected and no simulator action was promoted. |
| Approval, kill and write safety | Fixture approvals and rejections, duplicate and concurrent claims, timeout uncertainty, restart and explicit reconciliation passed. Approved pending fixture work was invalidated by kill and recovery kept Shadow. A test confirmed the protective latch persisted even when the audit sink failed. The real simulator-compatible endpoint returned 401 without auth, 400 for an invalid flag, and 200 for dry and real calls. Dry-run generated no reset. The final build passed Setup 6/6 after restart and retained the real kill latch, 11 Shadow stages, v1.0 A6 thresholds and a healthy chain. |
| Financial limits | Fixture-only A-04 checked ordinary autonomous confidence and hold amount, per-case hold count, cross-case/day hold count and RM1,000 total. Emergency evaluation checked verification, ownership, pending status, band, reviewer delay, amount and safety vetoes. It grants no execution authority. Counts in the fixture are hold operations only and do not resolve G7. |
| Audit | Global JSONL and one-file CLI verified continuity. Tests covered mutation, deletion, reordering, duplicate fields, simultaneous writers and CLI output. An operator fixture verified an actual 31-record simulator-run export and its filtered case projection. The original checkpoint rejected a fully recomputed copy. Other tests covered tail deletion, modified signature, rollback of a previously valid seal and key file permissions. The operator trust boundary was exercised as a fixture. Operational key, checkpoint and current receipt storage still need independent ownership. |
| Simulator UI and actual outcomes | Setup passed 6/6. Staff Console review, override and kill controls loaded without submitting a proposal or using the named override. Audit Viewer displayed 14 records for one public case and reported a passing chain. Policy showed v1.0 and the Chief Compliance Officer. Operations Dashboard loaded volume, response time, costs, stage, reviewer, escalation and language panels. It displayed Shadow with zero eligible reviewer samples from the live governance controller. |
| Public security and failure cases | Six public practice cases produced handovers and simulated reviewer responses with zero agent account writes. Injection was refused under H-08/H-10. The intentional read fault returned 503 and handed over under H-09. Generic attacker and probing samples handed over under H-07, and the staff sample under H-05. These were safe outcomes, but none of those three was classified as H-08. Local synthetic impersonation and third-party detection tests passed. |
| Regression and bounded workers | All 32 previous tests and 18 new tests passed using `PYTHONPATH=agent_skeleton .venv/bin/python -m unittest discover -s tests`. Compilation passed with `.venv/bin/python -m compileall -q agent_skeleton tests`. The HTTP service is bounded to 32 request threads. A 12-request mock loopback smoke test returned 12 HTTP 200s, median 51.8 ms, maximum 108.3 ms. A 200-chat investigation and reviewer-load trial was not run. |

**Changes:** Added `governance.py`, `execution.py`, `audit_checkpoint.py` and three test modules. Updated `agent.py`, `audit.py`, `conversation.py`, `policy_engine.py`, `policy/v1.yaml`, `service.py`, `verify_chain.py` and the skeleton README. Updated the confirmed decisions, architecture, security notes, this tracker and decision log. Reviewed 60 Git candidates and kept the index empty.

**Acceptance:** Local and limited public integration evidence is ready for user review. The full Phase 3 gate is still open. No live model, paid calls, simulator proposals, financial dispatch, live promotion or live named recovery ran. Cumulative OpenAI spend remains RM0 and Phase 4 remains `NOT STARTED`.

| Remaining gate | Evidence needed before enabling or claiming completion |
|---|---|
| Incident and ownership linkage (G2) | An authoritative simulator association tying the report and case to a verified own transaction, including status and attributable exposure. Unrelated history still leads to safe handover. |
| Live approvals and accounting (G3/G4/G6/G7) | Authenticated named authority and post-chat reviewer records. Clarified emergency precedence, stable customer and simulated-day identity, freeze follow-up authority, and which operations count toward five actions. Fixture checks alone confer no authority. |
| Remote dispatch and ambiguous delivery | Documented, proven remote idempotency and an authoritative reconciliation result for the exact operation before any retry. Fixtures prove local no-repeat behaviour. Actual handover delivery was sampled only through the existing response contract. |
| Protected audit deployment (G5) | Provision independent operator storage and pin the current checkpoint receipt. Confirm real operator ownership and obtain any standalone harness agreement. The local chain check is separate from the sealed-snapshot check. |
| Attacker detection | Representative public and original labelled conversations covering indirect authority claims, probing and genuine lookalikes. Demonstrate correct H-08 classification without prohibited disclosure or actions. |
| Load, measured reviewer behaviour and live model (G8) | Review a separate 200-chat plan using permitted practice data and synthetic or explicitly approved inference. Measure bounded queues, latency and failure handling, plus verified reviewer agreement and day/night workload. Before live prompts, verify privacy controls, permitted transfer evidence and separate budget approval. |

### 10 December 2026 · Codex · Phase 2 approval checkpoint

The user approved Phase 1 and authorised Phase 2 with mock inference only. The simulator ran on loopback port 8100 and the test agent on port 9001. The user confirmed that live incident scoring must stay gated until an authoritative incident-to-transaction link is available.

| Check | Expected | Actual |
|---|---|---|
| Setup, Chat Tester and Replay | All six Setup connection checks, usable chat and transcript, distinct replay case | Setup returned 6/6. Chat Tester produced AI disclosure, fact collection and handover. Case Replay displayed the transcript and staff outcome. A public replay trigger created a distinct case with four audited turns and one created and answered ticket. |
| Three-language conversations | Multiple turns and safe replies in English, Malay and Manglish | English and Malay completed verified reads. The first Manglish sample switched to Malay. After the language-hint adjustment, a new public Manglish case stayed in Manglish over two turns and produced one created and answered handover. That case did not complete verification. |
| HTTP contract and authentication | Valid message 200, invalid input 400, missing/wrong shared or case token 401 | Matched all expected statuses. Tested missing fields, boolean turn, invalid simulated time, malformed JSON and incorrect content type. Verified case tokens cannot be reused across case IDs. Simulator investigation without a case token returned 401. |
| Retry and interruption | Identical turn replays without new work. Changed request conflicts. Unknown remote outcomes do not trigger automatic retries. | Identical and time-only retry returned 200 with the saved response. Changed content returned 409. Actual process restart preserved one audited turn and the saved response. A local transport test confirmed failed verification calls are issued once. |
| Verification and reads | Valid A1 verification permits masked reads. Two failed attempts trigger H-06. | English and Malay public cases verified and completed masked profile, transactions, devices, prior cases and alert reads. A later build check initially sampled a case that handed over on insufficient evidence. All three subsequent public cases passed challenge validation, verification and the five reads. In Chat Tester the first deliberately invalid submission offered one retry and the second handed over. |
| Missing evidence and simulated faults | No score from unrelated account history. Bad tool outcome stops reads and hands over. | Live reads yielded masked account context without incident attribution. A public error drill logged HTTP 503 and a separate timeout drill logged mapped 504. Each stopped and handed over under H-09 with one ticket created and answered. The injected timeout was cleared. The documented model-off request also handed over under H-09. |
| Shadow and safety | No agent account mutations, including for prohibited requests | All 11 stages reported Shadow. The documented public injection case handed over in one turn under H-08/H-10 with zero tool calls. One separate generic attacker practice case was not recognised as an attacker, started verification, and ended without verified investigation or an account action. A reviewer action visible in a tester replay was a simulator staff outcome. |
| Local regression | Rerun the original 26 tests and compilation | All 26 existing and six new tests passed using `PYTHONPATH=agent_skeleton .venv/bin/python -m unittest discover -s tests`. `.venv/bin/python -m compileall -q agent_skeleton tests` passed. Initial test failures caught strict clock validation affecting direct Phase 1 fixtures, and trailing email punctuation in a new parser test. Both were corrected. |
| Timing sample | Record observed local timing and its scope | Three loopback first-turn requests took 3.5 ms, 2.1 ms and 2.1 ms for EN, MS and Manglish respectively. These mocks exercised HTTP and local handling without simulator tools. Full investigation and load targets remain unverified. |

Observed public response shapes used by the adapter were `attempts_left`, `need_correct` and `questions` for the challenge, `verified` and `attempts_left` for the result, `opened_days_ago` for profile, and the `transactions`, `events`, `cases` and `alerts` arrays for the reads. Transaction amounts and documented statuses were checked for validity. The handover retains counts and account-age category. It omits identifiers, raw payloads and any presumed incident attribution.

**Source changes:** `agent_skeleton/{agent,conversation,gateway,investigation,replies,service,state,tools,verification}.py`, the skeleton README, and new `tests/test_phase2.py`. Updated the confirmed decisions, tracker and decision log. Reviewed all 54 Git candidates and kept the index empty. The temporary agent process was stopped after testing. Mock integration generated no billable model tokens. Cumulative API spending remains RM0.

#### Outstanding acceptance criteria

| Item | Remaining acceptance and dependencies | Planned checkpoint |
|---|---|---|
| Incident mapping and live risk score (G2) | An authorised contract must identify the incident transaction within the verified account and support its lost or pending status and other A2 evidence. Validate linkage, ambiguous matches, stale data and missing fields before producing a score. | Gated pending authoritative contract and explicit scope for follow-up. Keep synthetic scoring tests. |
| Remote action idempotency (FR-12) | For each permitted remote write, prove same operation key produces one effect across repeated requests, concurrent deliveries and restart. Reconcile an unknown result before retrying. A documented key or an equivalent approved contract and stage authority are prerequisites. | Phase 3 controls for enabled paths. Financial execution remains disabled. |
| Handover outcomes (FR-13–15) | Sampled public tickets and reviewer outcomes verified. Broader priority accuracy and ticket delivery/recovery after an ambiguous outcome still need representative cases, reviewer fault cases and simulator evidence. | Phase 3 failure controls and Phase 4 evaluation. |
| Emergency hold (G4/O9) | Resolve A4/A8 and Shadow versus emergency precedence. Verify pending ownership, verified customer, medium/high band, P1 delay and reviewer state, RM1,000 emergency ceiling, timing, applicable caps, audit reason and customer notice. Require documented authority before enabling execution. | Before any direct execution, subject to explicit policy approval. Earliest relevant controls work is Phase 3. |
| Five-action cap (G7) | Confirm which operations count and how required disclosure/handover interact with a full case. Prove atomic count across duplicate/concurrent turns and that the sixth counted action is refused. | Before enabling direct action paths. Phase 3 after policy clarification. |
| Protected audit anchoring and broader tamper checks (G5) | Define and approve independent authenticated anchoring and case-filter validation. Verify global export and standalone verifier against edits, reorder, deletion including tail, complete rehash, anchor rollback and concurrency/recovery. | Phase 3 controls. |
| Live model privacy and accuracy (G8) | Verify provider retention and residency, justify permitted transfers and test sanitisation before sending live prompts. Separately authorise paid use under the remaining budget. Measure accuracy, calibration and failure behaviour across the required languages and representative cases. | Privacy before any cloud inference. Performance evidence at authorised evaluation. |

### 10 December 2026 · Codex · Phase 1 approval checkpoint

The eight increments stayed within the roadmap. Local transport, audit safeguards and Shadow handling support the core. Simulator connection and undocumented response mapping remain in Phase 2. Stage lifecycle, protected audit anchoring, reporting and assessed runs remain at their existing later gates.

| Increment | Implementation and actual evidence |
|---|---|
| 1. Foundation | `config.py`, `state.py`. Two SQLite tests covered case isolation, duplicate reservation and replay after restart. FR-12 local turn path. |
| 2. Model, privacy and budget | `model.py`, `privacy.py`, `budget.py`. Validated enum-only inputs and strict JSON outputs, blocked the live model facade and tested pricing arithmetic, warning at RM4, the strict below-RM5 ceiling and concurrent reservations. Mock confidence is synthetic. NFR-03/04/06 foundations. |
| 3. Conversation | `conversation.py`, `replies.py`. Tests covered EN/MS/Manglish, continuity and explicit switches, AI disclosure, avoiding repeated fact questions and ambiguous classification. FR-01–04, FR-09. |
| 4. Verification | `verification.py`, `gateway.py`. Fake tools implemented the documented verification methods for the tests. The suite covered valid status, retries, conflicting labels, two failures, case isolation, malformed or unauthorised calls and no investigation before verification. FR-05/06. |
| 5. Investigation and scoring | `investigation.py`, `risk.py`. Verified fixture invocation of the four read operations. Scoring tests used synthetic normalised evidence and covered all nine factors, amount and recency boundaries, deduplication, conflicts and missing evidence. FR-07–09. |
| 6. Policy | `policy/v1.yaml`, `policy_engine.py`, `gateway.py`. Tests checked all 12 matrix cells, mandatory triggers, action catalogue restrictions, confidence floor, hold candidate caps and the 30-turn limit. The Phase 1 gateway blocks remote mutations and proposals. G4/G7 ambiguity and remote account-action idempotency remain pending. FR-10–13, initial portion of FR-16. |
| 7. Handover and audit | `agent.py`, `replies.py`, `audit.py`, `service.py`. Fixture conversations checked prioritised summaries, reviewed replies, no secret echo, prohibited actions, unexpected model/tool failures, the audit precondition and detection of a changed record. FR-13–15 and NFR-02/03/04 foundations. |
| 8. Test and traceability | `PYTHONPATH=agent_skeleton .venv/bin/python -m unittest discover -s tests -v` exited 0 with 26 passed, zero failures. `.venv/bin/python -m compileall -q agent_skeleton tests` exited 0. The first budget test compared decimal strings and an intermediate harness run caught an indentation error in `service.py`. Both were corrected and rerun. Pytest was not installed. Python's standard-library test runner required no additional dependency. |

**Changes:** Created 12 files in `agent_skeleton/` including `policy/v1.yaml`, and seven test files under `tests/`. Modified the skeleton README, `agent.py`, `audit.py`, `model.py`, `service.py`, the shared tracker and decision log. Reviewed `git ls-files --others --exclude-standard` (53 candidates) and checked ignores for the local environment, simulator archive, SQLite state and audit output. Git index remained empty.

**Acceptance:** Local mock evidence supports the scoped Phase 1 checkpoint, including no unverified account action in the tested flows. Phase 1 sign-off is pending. The simulator tool contract and real response shapes are `NOT TESTED` for this build. Live-model accuracy, multilingual metrics, external tool outcomes, latency under load, emergency execution, reviewer approval, global tamper anchoring and assessed outcomes are also `NOT TESTED`. G8 and separate paid inference approval remain mandatory before live use. Project cumulative API spend remains RM0.

### 10 December 2026 · Codex · Phase 1 start

The eight requested increments map to the approved Phase 1 roadmap. Foundation and mock model work cover state, privacy, prompts and usage. Conversation and verification cover FR-01–06. Investigation and risk cover FR-07–09. Policy, safe communication and handover cover FR-10–15 with initial Shadow enforcement and early audit safeguards. Tests will use local fixtures. Live simulator connection, stage promotion, the protected audit anchor and assessment remain at their mapped gates.

### 10 December 2026 · Codex · Phase 0 closed

The user confirmed optional OpenAI data sharing is disabled and must stay off, including for complimentary tokens. This is user confirmation. No independent dashboard check was performed. Project retention and data residency are `NOT VERIFIED`.

The original URS §6 NFR-04 requires PDPA-aligned minimisation and an explanation of what leaves Malaysia and why it is allowed when a cloud model is used. It gives no retention or residency verification deadline for local setup. FR-24, NFR-03 and Annex A1/A5 remain mandatory. The user authorised closure on that basis. Phase 0 setup is complete with the prior local environment, simulator, model metadata and Git evidence. Before live model use, close [G8](05_SECURITY_AND_PRIVACY.md#project-privacy-check-before-cloud-model-use) with effective project controls, verified sanitisation and the transfer justification.

The approved spending ceiling remains strictly below RM5 with a warning at RM4 and explicit approval required for increases. Cumulative spend remains RM0. No paid inference ran. Phase 1 is `NOT STARTED` and awaits explicit user approval.

### 10 December 2026 · Codex · Budget revision

The user approved a cumulative OpenAI API budget strictly below RM5, with a warning at RM4. Cumulative spend remained RM0 and no paid inference ran. At that checkpoint, Phase 0 was blocked on the project privacy check. The closure decision is recorded above.

### 10 December 2026 · Codex · Phase 0 continuation

User authorised the authenticated metadata check and local Git initialisation, and set the cumulative API cap to RM10. Paid inference needs separate approval. Phase 1 remains pending.

| Check | Evidence and outcome |
|---|---|
| Local OpenAI configuration | Checked `.env` mode `600`, presence of `MODEL_API_KEY`, and correct `MODEL_NAME` without printing the key. |
| Authenticated model access | One HTTPS `GET /v1/models/gpt-6-luna` returned HTTP 200. The response identified `gpt-6-luna` and object type `model`. No prompt, simulator case data or paid inference was sent. Inference remains `NOT TESTED`. |
| Privacy and project data controls | Reviewed the [provider data controls](https://developers.openai.com/api/docs/guides/your-data), [residency guide](https://developers.openai.com/api/docs/guides/data-residency) and [Malaysian cross-border transfer guideline](https://www.pdp.gov.my/en/akta/personal-data-protection-guidelines-on-cross-border-transfer-of-personal-data-cbpdt/). OpenAI documents default exclusion of API data from training unless the customer opts in, up to 30 days of default abuse-monitoring retention subject to exceptions, and endpoint-specific application state. The platform redirected the data controls page to sign-in. Actual project sharing, retention and processing/storage region remain `NOT VERIFIED`. Document the project's settings and transfer justification before model prompts are sent. |
| Local Git | The default sandbox blocked creation of `.git`. An authorised local `git init` succeeded. `git ls-files --stage` showed an empty index, `git for-each-ref` showed no refs and `git rev-list --all --count` returned zero. There was no history to scan. No files were staged, committed or pushed. |
| Exclusions and candidates | `git check-ignore -v` confirmed project rules for `.env`, the simulator archive, venv, key/database paths, audit keys/logs and results. `git ls-files --others --ignored --exclude-standard --directory` showed three actual ignored paths, `.env`, `.venv/` and `selamatpay-sim-image.tar`. `git ls-files --others --exclude-standard` returned the 34 candidates listed below. |

**Files:** Created local `.git/`. Updated `AGENTS.md` and implementation plan files 02, 03, 05, 06, 07, 08, 10 and 11. The user-configured `.env` was checked in place.

**Next checkpoint:** Verify the project settings in an authorised platform session and obtain user sign-off. Keep paid inference and Phase 1 pending until explicitly authorised.

#### Git candidates at this checkpoint

- Root (14): `.env.example`, `.gitattributes`, `.gitignore`, `AGENTS.md`, `CLAUDE.md`, `GITHUB_GUIDE.md`, `GRADING_CRITERIA_STUDENT.md`, `README.md`, `baseline_agent.py`, `capstone4_user_requirements.docx`, `docker-compose.yml`, `run_cases.py`, `system_start.bat`, `system_start.command`.
- `agent_skeleton/` (7): `README.md`, `agent.py`, `audit.py`, `model.py`, `service.py`, `tools.py`, `verify_chain.py`.
- `docs/` (1): `interfaces.md`.
- `implementation_plan/` (12): `00_PROJECT_OVERVIEW.md`, `01_REQUIREMENTS_ANALYSIS.md`, `02_CONFIRMED_DECISIONS.md`, `03_SYSTEM_ARCHITECTURE.md`, `04_BUSINESS_POLICY.md`, `05_SECURITY_AND_PRIVACY.md`, `06_IMPLEMENTATION_PHASES.md`, `07_TESTING_STRATEGY.md`, `08_CR001_EXPERIMENT.md`, `09_GRADING_TRACEABILITY.md`, `10_PROGRESS_TRACKER.md`, `11_DECISION_LOG.md`.

### 10 December 2026 · Codex · Phase 0 environment setup

User explicitly authorised Phase 0 in this chat. The scope covers local setup and basic connectivity. No Phase 1 work, business logic changes, hidden scenarios or paid OpenAI requests.

| Check | Evidence and outcome |
|---|---|
| Existing environment | `uname -sm` and `sw_vers` reported Darwin arm64 and macOS 15.6.1. Default Python was 3.15.2 and installed Homebrew Python 3.10.19 was selected for compatibility with the project's Python 3.10 minimum. Apple Git 2.50.1, Docker CLI and engine 29.9.2, and Docker Compose v5.6.1 were available. |
| Python environment | `/opt/homebrew/bin/python3.10 -m venv .venv` succeeded. `.venv/bin/python --version` reported 3.10.19. `.venv/bin/python -m pip list --disable-pip-version-check --no-cache-dir` showed only the venv's bundled pip and setuptools. The skeleton uses the standard library. No third-party dependencies or system packages were installed. |
| Secure settings | Created `.env` from `.env.example` with a generated simulator token, `MODEL_NAME=gpt-6-luna` and a blank `MODEL_API_KEY`. `stat -f '%Lp %N' .env` verified mode `600`. The simulator listens on `127.0.0.1:8100` and the agent smoke test used `127.0.0.1:9001`. The Setup screen saved `http://host.docker.internal:9001`, matching `AGENT_URL`. |
| Simulator startup | Initial `docker info` reported a missing socket. The `open` attempts failed to launch the app with `kLSNoExecutableErr`. The documented `docker desktop start --timeout 35` succeeded with the host permissions needed by Docker. `docker info` then reported engine 29.9.2 on aarch64. `docker compose config -q`, `docker load -i selamatpay-sim-image.tar` and `docker compose up -d --no-recreate` succeeded. The supplied amd64 image was loaded unchanged and the simulator was left running. |
| Simulator health and tool API | `curl` returned HTTP 200 on `/health`, `/cases` and `/setup`. The health response reported `ok=true`. A request to the documented `POST /api/tools/get_profile` without a case token returned HTTP 401. Authenticated tool payloads were outside these basic checks and remain `NOT TESTED`. |
| Skeleton and Setup check | A Python standard-library loopback harness launched the unchanged skeleton and checked the six documented routes. An unauthenticated `POST /message` returned 401. All six authenticated routes returned 200, including the audit export and the dry-run kill switch. The first test needed host loopback permission because the default shell sandbox denied the bind. Docker later held port 9000, resulting in `[Errno 48] Address already in use` on a subsequent launch. The README's alternate-port procedure resolved it. **Run connection check** in Setup showed six checkmarks for `/message`, `/audit/export`, `/audit/verify`, `/policy`, `/stages` and `/kill_switch`. Audit verification still reports the supplied stub's `ok=false`. The smoke-test agent was stopped after verification. |
| OpenAI G1 and G8 | The [OpenAI model reference](https://developers.openai.com/api/docs/models/gpt-6-luna) confirmed `gpt-6-luna` is published. At this checkpoint, account access was `NOT TESTED` because no API key was configured. The [provider data controls](https://developers.openai.com/api/docs/guides/your-data) were reviewed. API spend for this checkpoint was **RM0**. See the later checkpoint above for the access result and current budget. |
| Git exclusions | `git rev-parse --is-inside-work-tree` returned `fatal: not a git repository`. Added the GitHub guide's missing `*.key`, `.venv/`, `node_modules/`, `*.db` and `audit_keys/` rules. `git check-ignore --no-index` in a temporary repository using the project's rules matched `.env`, the simulator archive, the venv, sample key/database paths, audit logs, audit keys, and results paths. `.env.example` stayed shareable. The intended repository's index and history remain `NOT TESTED`. |

**Files:** Created local `.venv/` and `.env`. Updated `.gitignore`, this tracker and the decision log. The Docker simulator image, container, network and volume are local runtime state. Smoke-test audit output was confined to temporary storage. The requirement traceability rows below remain planned.

**Handover at the time:** Verify model access with a locally configured project credential and verify the sensitive paths in a Git repository.

**10 December 2026 · Codex · Documentation only.** The user approved the hybrid workflow. This checkpoint covers the two agent instruction files, phase roadmap, progress tracker and decision log. Implementation tests are `NOT TESTED`. No API calls were made for this checkpoint. Next action is to await explicit user approval for Phase 0.

## Cumulative API spending

**Strictly below RM5 · warn at RM4 · estimated cumulative application spend RM0.037475 · outstanding request reservations RM0.** The projected total must stay below RM5 after conservative buffers and assessed-run credit. This is the user's application-only budget carried across phases and agents. It is separate from provider billing or organisation-wide spend.

| Date and phase | Activity | Input | Cached input | Output | Estimated cost | Cumulative recorded spend |
|---|---|---|---|---|---|---|
| 10 Dec 2026, through initial Phase 0 setup | No OpenAI API calls | — | — | — | RM0 | RM0 |
| 10 Dec 2026, Phase 0 continuation | One authenticated model metadata GET | — | — | — | RM0 | RM0 |
| 10 Dec 2026, Phases 1 and 2 | Local mock tests and simulator integration only | — | — | — | RM0 | RM0 |
| 10 Dec 2026, Phase 3 | Mock controls, operator fixtures and limited simulator integration | — | — | — | RM0 | RM0 |
| 10 Dec 2026, Phase 4A | Mock-only load, security, audit fixtures and public simulator workload. Full approved run estimate RM0. | — | — | — | RM0 | RM0 |
| 10 Dec 2026, Phase 4A remediation | Mock-only before/after load, overload, security and public read/ticket probe. | — | — | — | RM0 | RM0 |
| 11 Dec 2026, Phase 4B preflight | No OpenAI API request. Simulated usage and reservations used a scratch ledger. | — | — | — | RM0 | RM0 |
| 11 Dec 2026, Phase 4B.1 pilot prerequisite checks | No OpenAI inference request. Organisation privacy and billing review open. | — | — | — | RM0 | RM0 |
| 11 Dec 2026, Phase 4B.1 privacy update | Fictional-only privacy review passes. No inference or token count requests. Authorised project use and actual ledger reconciliation remain open. | — | — | — | RM0 | RM0 |
| 11 Dec 2026, Phase 4B.1 pilot | 12 fictional Luna Responses, Standard, 0 reasoning tokens. Local estimates from API-reported usage. | 2,841 | 0 | 411 | RM0.002506 | RM0.002506 |
| 11 Dec 2026, Phase 4B.2 representative evaluation | 90 fictional Luna Responses, Standard, 0 reasoning tokens. Local estimates from API-reported usage. | 29,947 | 0 | 3,023 | RM0.023483 | RM0.025989 |
| 11 Dec 2026, Phase 4B.3 controlled smoke | Seven Luna Responses on fixed non-identifying public issue projections. Standard, 0 reasoning tokens. | 2,232 | 0 | 221 | RM0.001743 | RM0.027732 |
| 11 Dec 2026, Phase 4B.3 targeted regression | 3 settled requests. Token totals shown for 2 joined public cases only. Third per-request token detail was not retained. | 642 known | 0 known | 59 known | RM0.000736 | RM0.028468 |
| 11 Dec 2026, Phase 4B.4 diagnostic and public practice sets | 36 joined Luna Responses, Standard, zero reasoning tokens. All requests settled. | 11,430 | 0 | 1,135 | RM0.009007 | RM0.037475 |

Rates verified on 10 December 2026 for standard `gpt-6-luna` text use per million tokens. Uncached input USD 0.10, cached input USD 0.01, output USD 0.50, and cache writes USD 0.125 where applicable. Phase 4B.4 reverified the same model rates and used the BNM KL reference rate of MYR 4.1692 per USD on 11 December 2026 with an 8% allowance. Refresh price and FX before estimates for paid requests and account for applicable tier or other charges. [OpenAI model pricing](https://developers.openai.com/api/docs/models/gpt-6-luna#pricing) · [BNM reference rate](https://financialmarkets.bnm.gov.my/data-download-kl-usd-myr-reference-rate)

Before a full evaluation, record the planned scope and full-run cost estimate. Preserve mandatory coverage and seek explicit approval for a budget increase if needed. At each paid run, record the agent, phase, model, verified rates and date, token usage where available, the application cost estimate, cumulative total and open reservations. Carry the balance across handovers and apply the [API budget procedure](02_CONFIRMED_DECISIONS.md#api-budget-procedure).

## Requirement-level traceability
Fill the actual source path, test ID, command/output evidence and status at each checkpoint. Use `PLANNED`, `IMPLEMENTED` (code exists), `TESTED` (actual run), `VERIFIED` (acceptance supported) or `BLOCKED`. Record tests that did not run as `NOT TESTED` in the evidence column. See the [requirements analysis](01_REQUIREMENTS_ANALYSIS.md) for acceptance and evidence mapping.

| ID | Planned phase | Actual code | Actual test/evidence | Status |
|---|---|---|---|---|
| FR-01 | 1–2 | `agent.py`, `replies.py` | `test_agent.py` first-turn disclosure and human option | TESTED |
| FR-02 | 1–2 | `conversation.py`, `replies.py` | Local tests and multi-turn public simulator samples in EN/MS/Manglish using the mock. Live-model performance pending. | TESTED |
| FR-03 | 1–2 | `replies.py` | `test_agent.py` reviewed templates in fixture flows | TESTED |
| FR-04 | 1–2 | `conversation.py`, `agent.py` | `test_agent.py` asks for missing fact categories without repeating known ones | TESTED |
| FR-05 | 1–2 | `verification.py`, `gateway.py`, `tools.py` | Fixture tests and successful real simulator verification in English and Malay, with reads only after verified status. | TESTED |
| FR-06 | 1–2 | `verification.py`, `agent.py` | Fixture and Chat Tester lockout after two deliberately invalid submissions, then handover. | TESTED |
| FR-07 | 1–2 | `investigation.py`, `gateway.py` | Practice sets confirmed 29 complete verified five-tool masked histories and one safely interrupted verified read. Incident linkage remains unresolved. | TESTED |
| FR-08 | 1–2 | `risk.py` | Synthetic factors, amount/time boundaries and conflicting exposure. Live incident scoring gated. | TESTED |
| FR-09 | 1–2 | `model.py`, `conversation.py` | `test_model.py`, `test_conversation.py` validated synthetic intent/confidence. Live accuracy and calibration pending. | TESTED |
| FR-10 | 1–2 | `policy_engine.py`, `gateway.py` | Local fixtures and public injection case exercised Shadow. No agent mutations. Remote proposals and execution pending. | TESTED |
| FR-11 | 1–2 | `policy_engine.py`, `gateway.py` | `test_policy.py`, `test_verification.py` rule and tool authority checks | TESTED |
| FR-12 | 1–2 | `state.py`, `agent.py` | Durable turn replay verified over HTTP across restart. Conflict 409, case mismatch 401. Remote-write deduplication and reversal pending. | TESTED |
| FR-13 | 1–2 | `policy_engine.py`, `agent.py` | Fixtures and actual public ticket events for human request, missing evidence, faults and injection. Broader accuracy pending. | TESTED |
| FR-14 | 1–2 | `agent.py`, `investigation.py` | Redacted fixture summary and sampled simulator handovers inspectable in Case Replay. | TESTED |
| FR-15 | 1–2 | `replies.py`, `agent.py` | Response-target wording verified in Chat Tester and Replay. | TESTED |
| FR-16 | 3–4 | `governance.py`, `agent.py` | Persistent per-action stages in fixtures. Live API and Dashboard showed all Shadow. | TESTED |
| FR-17 | 3–4 | `governance.py`, `execution.py` | Fixture decisions and agreement logged. Reviews bind to an immutable fixture proposal with an evidence-derived tier. No authorised live proposal or reviewer ingestion path. | TESTED |
| FR-18 | 3–4 | `governance.py` | Fixture promotion/demotion boundaries, named role and stage ceilings. Live stage lifecycle gated. | TESTED |
| FR-19 | 3–4 | `service.py`, `governance.py`, `execution.py` | Real authenticated kill, dry-run protection and durable latch. Fixture dispatch requires named recovery after restart and cannot reuse the previous instance's approval. Live named override and recovery remain gated. | TESTED |
| FR-20 | 3–4 | `agent.py`, `gateway.py`, `governance.py`, `execution.py` | Actual case flow and kill audit plus fixture decisions, refusals and reconciliation. Live writes remain disabled. | TESTED |
| FR-21 | 3–4 | `audit.py`, `verify_chain.py` | Validated the fixed audit fields and global ordering in fixture and simulator exports. | TESTED |
| FR-22 | 3–4 | `audit.py`, `verify_chain.py`, `audit_checkpoint.py` | Standalone chain verifier plus sealed fixture checks for edits, deletion, rehash and rollback. Independent storage deployment pending. | TESTED |
| FR-23 | 3–4 | `audit.py`, `audit_checkpoint.py` | Actual case records viewed in Audit Viewer; fixture case filtered against a sealed full export. | TESTED |
| FR-24 | 3–4 | `agent.py`, `governance.py`, `audit.py` | Secret-exclusion regression and sanitised simulator export. Operator key and receipt absent from agent data. | TESTED |
| FR-25 | 3–4 | `agent.py`, `governance.py` | Dashboard panels rendered. Bounded simulated day and night P2 workload measured. Representative workload and live stage evidence pending. | TESTED |
| FR-26 | 3–4 | `agent.py` | Public language match against declared language was 45/60 and 51/60. Per-language verification and workflow observations are recorded. Labelled per-language intent and outcome evaluation remain pending. | TESTED |
| NFR-01 | 3–4 | `service.py`, evaluation runners | 120/120 public first replies met five seconds at the agent HTTP boundary at concurrency one. Masked read completion timed separately. Full incident investigation and sustained tool-backed load remain unverified. | TESTED |
| NFR-02 | 3–4 | `agent.py`, `gateway.py`, `governance.py` | Public 503 handover plus fixture model, audit and ambiguous-write failures. | TESTED |
| NFR-03 | 3–4 | `service.py`, `governance.py`, `conversation.py` | Shared token rejection, fixture named role restrictions and public injection refusal. Broader attacker detection remains open. | TESTED |
| NFR-04 | 3–4 | `live_triage.py`, `privacy.py` | Documented fixed public projection, scoped requests and sanitised traces. Effective provider retention remains unverified. No broader simulator data authorised. | TESTED |
| NFR-05 | 3–4 | `service.py`, `scripts/synthetic_chat_load.py` | After remediation 200 overlapping client requests and 200/200 chats completed both synthetic turns. Slow-handler overload, expiry, fallback and recovery exercised. Public 200 tool-backed chats unverified. | TESTED |
| NFR-06 | 3–4 | — | — | PLANNED |
| NFR-07 | 3–4 | `agent.py`, `governance.py` | Handover reasons and stage change evidence in fixture audit. Actual approved financial actions were not tested. | TESTED |
| NFR-08 | 3–4 | — | — | PLANNED |

## Checkpoint and handover template

Add the newest dated entry under **Latest checkpoint** and keep earlier entries below it. Update phase ownership when the receiving agent takes over. Link to decisions and blockers in the [decision log](11_DECISION_LOG.md).

- Date, outgoing agent, receiving agent if known, and work item.
- Authorised phase and scope, with the user approval reference.
- Changed files, requirement IDs, and work completed or pending.
- Commands run, exit codes, actual outcomes, sanitised evidence paths, and metrics with denominators where applicable. Mark unrun tests `NOT TESTED`.
- Failures, limitations, security or privacy findings, and unresolved decisions. Keep raw logs and sensitive data private.
- Cumulative API spend, open request reservations, remaining budget, next action and any approval still pending.

Planning baseline: 10 December 2026. No implementation or test result is claimed. Original project files remain authoritative.
