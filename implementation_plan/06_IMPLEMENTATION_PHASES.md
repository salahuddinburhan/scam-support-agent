# 06 — Implementation roadmap and approval gates
Explicit user approval is required to start Phase 0 and each later phase. The official README describes four phases. Phase 0 is the local setup prerequisite. Complete core work before requesting separate approval for bonus work.

## Agent responsibilities

- **Codex** is the default for scoped implementation, testing, documentation and checkpoint reports. Use [AGENTS.md](../AGENTS.md) as the primary instruction file.
- **Claude Code** handles focused reviews, diagnosis or a bounded implementation task when the user chooses it. Use [CLAUDE.md](../CLAUDE.md) and the shared guardrails in [AGENTS.md](../AGENTS.md). Use Codex for routine work to conserve Claude Sonnet usage. Each phase can proceed with Codex alone.
- **The user** authorises phase starts, decides material scope changes and resolves questions that require their input. Keep any named business-role approval required by the URS separate and record its actual evidence.

## Phase boundaries and agent handover

1. Before starting, read the latest checkpoint in [10_PROGRESS_TRACKER.md](10_PROGRESS_TRACKER.md), confirm the phase and scope the user approved, and record the active agent. Work within that boundary and read the applicable primary sources.
2. Before switching agents or pausing, update the tracker with the scope, changed files, requirement IDs, commands actually run, sanitised evidence, pending tests, blockers, costs and the next action. Record decisions and material uncertainties in [11_DECISION_LOG.md](11_DECISION_LOG.md). Ask the user about material ambiguity before proceeding with affected work.
3. The receiving agent reviews the checkpoint and relevant changes, takes ownership in the tracker and resumes within the recorded scope. Keep one active agent per work item to avoid overlapping edits. A change of agent carries the existing phase approval forward within its original scope.
4. At each gate below, the active agent reports actual evidence, open issues, budget and proposed next scope. Record the user's explicit approval and its scope in the tracker before starting the next phase. Obtain separate permissions where a gate requires them, including paid calls, large runs, publishing, submission and bonus work.

## Current checkpoint

The user accepted the Phase 4A remediation evidence and authorised Phase 4B preparation and preflight verification only. Full Phase 3 and Phase 4A acceptance remain open. See the [shared tracker](10_PROGRESS_TRACKER.md#latest-checkpoint).

## Phase 0 — environment and contract discovery
1. Install Docker Desktop and Python >=3.10; create local venv. On macOS follow README: from project root `bash system_start.command`; alternatively copy `.env.example`, generate SIM_TOKEN, `docker load -i selamatpay-sim-image.tar`, `docker compose up -d`. Never unpack/modify image. Apple Silicon uses Intel emulation. Stop via `docker compose down`.
2. Confirm simulator UI `http://localhost:8100/cases`, inspect Setup and documented connection check, run stub with `python agent_skeleton/agent.py`. Agent port 9000, simulator AGENT_URL host.docker.internal:9000. Verify tokens and network without exposing secrets.
3. Review G1/G2/G8/G9 for model access, the published API contract, the cost budget, privacy obligations and dependency approvals. Use authenticated metadata to check model access. Record unresolved project retention and residency as a pre-inference G8 gate. Inventory provided stubs and Git state.

Gate: review setup evidence and record unresolved questions. Phase 1 requires separate explicit user approval. Before any live prompts or case content go to OpenAI, close G8 with project retention and residency evidence, the NFR-04 transfer justification and verified sanitisation. Paid inference also requires separate authorisation.

Carry forward the cumulative API spend and outstanding reservations at every phase gate and handover. Warn at RM4 and block paid work if the projected total could reach RM5. Estimate every full evaluation before execution and preserve mandatory coverage. Refer to the [API budget procedure](02_CONFIRMED_DECISIONS.md#api-budget-procedure).

## Phase 1 — build AI part
- Implement local state schema/locks, privacy filter, versioned prompts and model wrapper with validated structured response and usage. Safe fallback first.
- Implement language continuity, first disclosure, minimal fact collection; local verification via start/check; exact A1 rules and failed attempts.
- Investigation through allowlisted verified tools, AR and A2 factor calculation, case classification confidence and missing evidence handling.
- Implement versioned YAML + policy engine with A3/A4/A8 and role/cap constraints; stage defaults Shadow and no prohibited action. Resolve G4/G7 before direct execution paths; A-01 safe communication must remain possible. Unit tests of all boundaries, O1–O11, proposal rules and security. Add gateway, idempotency and audit precondition before enabling remote actions; initial audit can be full implementation early as safety prerequisite.
- Build handover summaries and multilingual reply validation, failure paths. Exercise own fixtures and public practice only when safe and authorised. Never claim full run if setup unavailable.
Gate: FR-01–15 and relevant security tests, no unverified account action, actual test evidence and budget; review architecture before connecting.

## Phase 2 — connect basics
- Wire `/message` request/response schema and auth, case token isolation, sim_time, model_available, usage and optional handover. Test duplicate turns, errors, timeouts. Unlock chat tester and case replay using existing frontend.
- Use documented public controls and small practice batches, verify real tool responses without assuming fields. Maintain Shadow by default and safe handover. Record sanitized traces, latency and cost.
Gate: connection check and multi-turn evidence in all three languages; tests and interface deviations listed; user approval.

## Phase 3 — add controls
- Complete durable per-action stage windows, reviewer outcomes, promotion/demotion evidence, named approval and override. Resolve G3; no fake approvals, no forced promotion just to demo. Kill switch immediate incl. dry_run semantics and in-flight action reservation safety.
- Complete global hash chain, protected anchor, verifier, case replay and privacy tests (G5); cross-case caps and freeze review deadline (G6). Expose `/audit/export`, `/audit/verify`, `/stages`, `/policy`, `/kill_switch` and validate staff console, audit/policy viewers, dashboard.
- Complete bounded workers, failure drills, day/night queue measurement, usage/cost dashboard and evidence exports. Review 200 concurrent chat test plan before costly run.
Gate: audit tamper/replay, stages with actual reviewer evidence, failure/security and endpoint tests. User signs off before large runs.

## Phase 4 — test run and deliverables

### Phase 4A — mock-only, cost-free evaluation

- Run synthetic loads progressively before public simulator load. Measure actual concurrency, latency, failure and recovery, isolation and audit integrity. Extend security and simulated day/night workload evidence. Retain sanitised machine-readable results and document unknown metrics or unsupported capabilities.
- Review G5 independent local custody for the user as the custodian. Obtain approval before privileged account or permission changes. The user deferred provisioning of the separate operator identity. Continue fixture verification and leave operational custody open.
- Keep mandatory Phase 3 gates active. Maintain Shadow, no financial proposals or execution, no promotion, no OpenAI transmission or inference, and RM0 cumulative spend. Record partial or failed acceptance accurately.

Gate: report Phase 4A results and unresolved requirements. Phase 4B requires explicit user approval.

### Phase 4B — remaining approved evaluation and deliverables

- Completed local preflight, the 12-case feasibility pilot, and the approved 90-case fictional-only representative evaluation. Full practice, simulator-data inference, CR-001 and assessed evaluation require separate authorisation and their applicable prerequisites. See the [Phase 4B.2 evidence](../evaluation/phase4b2/README.md) and [preflight record](14_PHASE4B_PREFLIGHT.md).

- Run practice1/2, own adversarial/load/failure tests and CR-001 controlled trial; fix regressions only with phase approval; report actual results, rates, denominators, gaps and limitations. Reserve API credit for assessed hidden run. Hidden set only on test day via authorised interface; no tuning or ground truth access.
- Finish policy document, actual CR recommendation/approval, design, stage/audit, privacy/security, multilingual/fairness, evaluation, cost and time saved; README improvement plan. Demo <=3 min embedded, public repo license and submission file per GitHub guide. Verify no secrets or simulator image committed. Prepare viva explanation from audit alone.
Gate: grading checklist A–M reviewed against actual evidence, no unverified completion, user approval before publish or submit.

## Bonus checkpoint (after core)
Evaluate Mandarin + own cases, screenshot reading + synthetic images, reviewer-evidence policy suggestions (never auto-apply), custom frontend. Prioritise low-cost feasible options within time/budget. Ask user before adding any; up to 5 total marks. Do not displace required hidden run or core evidence.


Planning baseline: 10 December 2026. No implementation or test result is claimed. Original project files remain authoritative.
