# SelamatPay Fraud Operations Dashboard

**Status** — F1 approved. F2 Overview and Evaluation & Analytics implemented and verified on 12 December 2026. The user subsequently asked to remove unfinished pages from the sidebar. The current release exposes Overview and Evaluation & Analytics. Later phases remain pending approval.

## 1. Assignment alignment and scope

The original assignment supplies the Chat Tester, Case Replay, Staff Console, Audit Viewer, Policy Viewer and Operations Dashboard. It permits an original frontend as a bonus. The rubric awards up to five marks across all bonus options and assesses the underlying controls and evidence separately. The proposed dashboard upgrades the existing Evaluation Explorer as a local, read-only companion to the supplied screens. [Assignment brief §§1, 4, 9–11](../ASSIGNMENT_README.md) · [Student rubric](../GRADING_CRITERIA_STUDENT.md) · [Submission requirements](../GITHUB_GUIDE.md)

| Source | Dashboard contribution | Evidence boundary |
|---|---|---|
| URS FR-25/26, NFR-01/05/06 and rubric G/I/K/L | Show case volume, response times, action stages, handovers, language results and estimated cost where measured | Live reviewer agreement and workload require their own data source. Public and synthetic timings use distinct clocks, cohorts and denominators |
| URS FR-05/07–15, Annex A1/A2/A4/A8 and rubric B/C/D | Explain the sequence from verification and investigation to policy and handover using approved evidence | Public hold effects establish simulator execution only. Victim status, wrongful holds, fairness and correct handover rates need authoritative outcomes |
| URS FR-16–24, Annex A6/A7 and rubric E/F | Show live stages and policy, a sanitised audit walkthrough and separately labelled fixture results | Named authority, full reviewer agreement, live stage changes and independent checkpoint custody retain their documented gates |
| URS NFR-03/04 and rubric H | Keep secrets server-side and expose narrowly scoped, read-only views | Existing privacy approval applies to its recorded scope. The dashboard sends no model requests |

Use SP-URS-004 v1.1 §§3–8 and Annexes A–E for requirements, authority, acceptance, deliverables, terminology, policy history and CR-001. Annex E supplies the comparison, and the active rules come from policy v1.0. Keep the frozen V2 prompt, assessment configuration, policy and evaluation artefacts under their existing controls. UI work confers no financial or reviewer authority. [Original URS](../capstone4_user_requirements.docx) · [Published simulator contract](../docs/interfaces.md) · [Approved decisions](02_CONFIRMED_DECISIONS.md)

## 2. Recommended stack

The user approved **semantic HTML, modern CSS and vanilla JavaScript ES modules** for F1. Reuse the existing Python standard-library companion server. CSS custom properties, reusable DOM components, CSS bar charts and accessible data tables cover the proposed interactions. Serve local assets and use system typography. This path adds no runtime or npm dependencies, works with the existing Node built-in test harness and keeps the project easy to explain during the viva. Node and npm are already present on the current Mac. [Explorer](../docs/submission/evidence.html) · [Companion server](../scripts/serve_evidence_frontend.py) · [Current frontend check](../scripts/check_submission_frontend.cjs)

| Option | Assessment |
|---|---|
| React + Vite | Appropriate if the dashboard later needs more shared state, filtering and component composition. A client-only build can still be served by Python. Adds npm packages, a lockfile and a Node build step. Consider as a separately approved option if UI complexity warrants it |
| Tailwind CSS | Works with Vite and compiles to CSS. CSS tokens and a small component stylesheet already meet this scope |
| Lucide | Appropriate for consistent navigation icons if separately approved. Use labelled controls and decorative icons with accessible names on the controls |
| Recharts | Useful for several linked, interactive React charts. The initial comparisons need labelled bars and accessible tables. Revisit if the evidence grows |

The lecturer allows a custom frontend. The choice of additional packages and any change to the approved project stack require user approval under AGENTS.md. Before adopting a package, select compatible versions, check dependency and licence obligations, pin the lockfile, and document a reproducible build. Keep the agent runtime pure Python. [AGENTS.md](../AGENTS.md) · [React](https://react.dev/learn/build-a-react-app-from-scratch) · [Vite](https://vite.dev/guide/) · [Tailwind CSS](https://tailwindcss.com/docs/installation/using-vite) · [Lucide](https://lucide.dev/guide/react/) · [Recharts](https://recharts.github.io/en-US/guide/installation/)

## 3. Information architecture and layout

Use a navy sidebar with eight destinations grouped under **Operations** (Overview, Chat, Investigation, Reviewer), **Controls** (Policy, Audit) and **Evidence** (Evaluation, System Status). The desktop shell pairs the sidebar with a light content canvas, compact header and workspace title. Use teal for primary actions, emerald for confirmed success, amber for limits and muted red for failures. Status always has a text label. At narrow widths, switch to a collapsible navigation drawer, stack split panels and keep wide tables within scroll containers. Preserve keyboard order and visible focus. Use tabular numerals for time, counts and RM values.

Each panel carries a source label: **Live local agent**, **Historical evaluation** or **Local fixture**. Live panels show the last successful check and clear superseded values on a failed refresh. Historical panels show the run cohort and recorded mode. Fixture panels show the origin and what the demonstration establishes. Use **Unavailable** with a reason for missing data and display zero only where the source records zero.

| Page | Proposed layout | Interaction and boundary |
|---|---|---|
| **Overview Dashboard** | Live strip for agent reachability, policy, stages and hash-chain status. Separate historical cards for case volume and first-response latency. Priority bars and a short table for a selected practice cohort | One cohort selector controls the historical panels. Include links to its evidence and to the applicable provided simulator screens. No combined live and historical KPI |
| **AI Chat Playground** | Language and scenario picker, step-through chat pane, side panel for observed classification, refusal or fallback evidence | Replay reviewed excerpts from existing authored fixtures with any expected label clearly marked. Include an external link to the supplied Chat Tester via Setup. The dashboard has no free-text dispatch, token entry, OTP form, attachment upload or live-model toggle |
| **Case Investigation Explorer** | Allowlisted evidence selector and timeline, with verification/read/handover summary and a separate local fixture showing A2 factors or eligibility | Open a saved sanitised diagnostic or an existing authored fixture. A missing risk score is unavailable. Use the supplied Case Replay for permitted simulator sessions. The dashboard accepts no raw case ID, history search or replay trigger |
| **Reviewer Workspace** | Historical P1/P2/P3 and day/night queue summary, response target table, proposal outcome counts and a separate local reviewer advisory panel | Display answered, unresolved, approved, rejected and simulated effect counts with their distinct denominators. Link to the provided Staff Console. The workspace has no approval, rejection, retry or assignment controls |
| **Policy and Governance** | Live version banner, per-action stage table, read-only matrix and threshold reference with rule explanations | Get version and stages from live endpoints. Use a reviewed baseline reference for explanatory text. Show CR-001 with its historical and fixture evidence. Operational reviewer agreement and named approval remain unavailable. No active-policy editing, stage changes or kill switch control |
| **Audit Trail** | Live hash-chain result header and saved event timeline with event detail and source/coverage labels | Use the sanitised diagnostic derivative and recorded tamper fixtures. Show independent custody separately from runtime chain status. Provide the official Audit Viewer path via Setup and the verifier instructions. Keep raw export, live case search and re-identification outside the dashboard |
| **Evaluation and Analytics** | Cohort tabs for pilot, fictional V2, public Shadow/A4-A8, CR-001 and synthetic load. Metric cards, confusion matrix where labelled, comparison tables and evidence links | Default to one cohort. Offer set, language or arm filters only where the source supports that breakdown. Keep wrong-hold rate, victim protection and official assessment results unavailable where evidence is absent |
| **System Status** | Service status and refresh time, policy/stage counts, audit-check scope, model mode with provenance and runbook links | Show agent reachability from the companion. Current model mode is unavailable with the existing endpoints. Historical Setup results can be shown with their run labels. A live simulator check would be a separately approved read-only addition and would establish practice-clock reachability only |

## 4. Reusable components

| Component | Contract |
|---|---|
| App shell, page header, navigation drawer | Active destination, keyboard-visible focus and a skip link. Keep page title and scope visible |
| Source label and evidence panel | Scope, cohort, recorded mode, source, measurement date when available and one limitation |
| Metric card and comparison table | Value, unit, numerator and denominator where applicable, and a null state. Use a consistent RM precision appropriate to the source |
| Chart and legend | Label values and units directly. Use an adjacent table with equivalent values, including labels and denominators |
| Timeline and detail panel | Ordered allowlisted events, friendly label, verification or fixture scope and sanitised evidence summary |
| Stage and priority indicator | Preserve stage and P1/P2/P3 vocabulary. Use text and shape alongside colour |
| Status and filter controls | Loading, unavailable, empty and ready states. Filters operate on the scoped view data. Announce refresh outcomes without repeatedly announcing the whole page |

## 5. Browser-to-backend mapping

```text
Browser on loopback
  ├─ Dashboard assets and reviewed evidence manifest
  └─ GET /status on the same companion origin
       └─ Authenticated GET /policy, GET /stages and GET /audit/verify
          on the configured local agent listener
```

The existing companion defaults to port 9020 and upstream port 9000. Use its existing `--agent-port` option to match the actual active local listener, such as 9018 for the earlier practice setup. The companion already validates the Host header, holds `SIM_TOKEN` server-side and returns only `policy_version`, per-action `stages` and `audit_ok`. It reports 503 when the status collection fails. The launcher’s local `model_mode` property and startup banner are not exposed by its HTTP routes. [Companion implementation](../scripts/serve_evidence_frontend.py#L22) · [Agent HTTP routes](../agent_skeleton/service.py#L88) · [Assessment launcher](../scripts/serve_assessment.py#L94)

| Scope | Existing upstream | Browser contract or proposed minimal addition |
|---|---|---|
| Live Overview, Policy, Audit header and System | Agent `GET /policy`, `GET /stages`, `GET /audit/verify` | Reuse companion `GET /status`. Derive stage counts from the returned entries and verify coverage before claiming all eleven. Show the browser’s successful check time |
| All historical and fixture pages | Saved reports, aggregates and sanitised evidence | Extend companion static serving to a fixed asset allowlist and one reviewed evidence manifest bundled with the dashboard. These would be companion resources. There is no need for an agent endpoint |
| More detailed live policy or status, optional | Existing policy JSON. Current mode is a Python property | If approved, project an allowlisted subset of policy fields server-side. Exact live mode would require a separately reviewed, sanitised status contract or launcher integration. Configure the display as unavailable until that evidence exists |
| Real chat, replay and ticket operations | Simulator provides screens. `POST /message` requires both simulator authentication and case context. `get_ticket` is case-token scoped. Practice `GET /events/stream` contains case events | Use links to documented Setup `/setup` and Case Monitor `/cases`, then the supplied screens. No browser proxy for message, tools, case events or practice controls |
| Complete audit export, governance mutations and official scoring | Agent `GET /audit/export`, `POST /kill_switch`. No student-documented aggregate live queue, named reviewer approval/promotion or official score feed for this deployment | Keep raw export and controls in the established operator workflow. Live queue depth/SLAs, authoritative incident linkage, named approvals, agreement, independent custody status and assessed results stay unavailable unless authorised evidence covers them |

The proposed implementation needs only a companion-server static-asset change. Live case data, detailed telemetry and model mode are outside that minimum. A separate read-only practice status check could use the documented `GET /clock` after approval. Its response would establish that the documented clock endpoint is reachable. [Interfaces §§1–6](../docs/interfaces.md)

## 6. Metric and evidence registry

Expose only the following fields. Every metric carries its source path, cohort, mode, unit, sample size or numerator/denominator when available, and relevant limitations. If an artefact lacks a reliable recording date, identify it by its recorded cohort. Keep original artefacts intact and regenerate a reviewed browser-safe projection.

| Displayed value | Origin and calculation |
|---|---|
| Agent reachable, checked at, active policy version, stages, current chain check | Companion `/status`. The client records time of successful fetch. The stage count groups returned action entries. `audit_ok` represents a local runtime chain check, with operator seal status represented separately |
| Rule matrix and approval thresholds | Reviewed browser-safe projection of [policy v1.0](../agent_skeleton/policy/v1.yaml) and original URS Annex A. The reference displays its version. Live policy version appears in a separate field |
| Practice volume, completed/attempted, handover by priority and shift, day/night wait, SLA, peak unanswered | Choose the older live-adapter public Shadow [metrics](../evaluation/phase4b4/metrics.json), the later mock [A4/A8 results](../evaluation/handover-a8/results.json), or the mock [CR-001 arms](../evaluation/cr001/public-mock/). Display statistics provided by each selected source only. Shift uses simulator time (20:00–07:59 for night) and answered tickets supply reviewer wait |
| Public proposal outcomes and simulated hold effects | Later [A4/A8 results](../evaluation/handover-a8/results.json) and [CR-001 aggregates](../evaluation/cr001/public-mock/), separated into proposed, approved, rejected, matched effect success or failure, and ambiguous where recorded. Each has its own denominator. Full A9 cost stays unavailable. The A9 human-handled component uses the recorded distinct human-handled case count and the RM12 scenario assumption |
| Public first reply, masked-read counts or timing, verification and handover observations | [Public evaluation](../evaluation/phase4b4/README.md) and [mock timing/report](../evaluation/cr001/README.md). Label the measurement boundary, and keep elapsed HTTP time, read-tool spans and simulated waits separate. First-turn public language agreement uses the declared case language and the cohort-specific matching method |
| Investigation timeline, H-09 and audit reconstruction | Pull event categories and safe values from the approved [sanitised diagnostic](../evaluation/phase4b4/read-fault.jsonl) and its [walkthrough](../docs/submission/AUDIT.md). Strip case labels, arbitrary text and linkable references from the browser projection. Show verification outcome, tool failure, handover priority and recorded checkpoint when present |
| Authored chat paths and fixture factors | Existing authored [Mandarin tests](../tests/test_mandarin.py), [A10 examples](../tests/test_a10_handover.py) and [CR-001 fixtures](../evaluation/cr001/results.json). Publish hand-reviewed excerpts with no verification values. Expected labels and observed results stay separate. Show fixture risk factors or eligibility only where actually recorded |
| Reviewer advisory | Reviewed projection of the [reviewer fixture results](../evaluation/bonus/reviewer-fixture-results.json). Show fixture denominators and the advisory draft. Leave real reviewer identity, agreement and production staffing unavailable |
| Pilot and fictional V2 classification, accuracy by language/class, attacker signals, schema validity, confusion matrix, latency and tokens | [12-case pilot report](../evaluation/phase4b1/README.md) and [90-case metrics](../evaluation/phase4b2/metrics.json). Confusion matrix and per-class scores appear only in cohorts with those recorded fields. Model HTTP latency stays labelled separately from agent first response. Fictional attacker detection measures classification only |
| Synthetic 200-chat overlap, completion, replies, queue and latency | [Measured mock load artefact](../evaluation/phase4a/remediation/load-after-200.json). Show peak active clients and peak agent work separately. Exclude overload rejections from successful replies. Preserve the synthetic scope |
| CR-001 threshold comparison | Compare the [34 authored paired fixtures](../evaluation/cr001/results.json) separately from the [four public mock Shadow arms](../evaluation/cr001/README.md#public-mock-shadow-comparison). Display threshold, evaluated cohort, eligible cases/checks and workload as applicable. Keep policy v1.0 as the active policy |
| Estimated API expenditure and cost per case | [Recorded public usage and estimate](../evaluation/phase4b4/README.md#usage-and-reconciliation) and [cumulative spending checkpoint](10_PROGRESS_TRACKER.md#cumulative-api-spending). Keep measured token counts, estimated RM spend and projections for 20,000 cases distinct. The recorded RM0.037475 is a historical application estimate. No live ledger or billing access |
| Tamper fixtures and unavailable outcomes | [Recorded verifier evidence](../docs/submission/AUDIT.md#standalone-and-sealed-verification). Declare timely victim protection, wrongful-hold/freeze and fairness rates, authoritative incident joins, assessed scores and operational reviewer agreement unavailable where labels or authority are absent |

## 7. Proposed folder structure

```text
frontend/
  index.html
  assets/
    dashboard.css
  src/
    app.js
    components/
    pages/
    status.js
    evidence.js
  evidence/
    manifest.json
scripts/
  serve_evidence_frontend.py       # existing companion, extend static routing after approval
  check_submission_frontend.cjs    # existing built-in check, extend after approval
docs/submission/evidence.html       # existing offline reference and fallback entry
evaluation/                         # existing evidence inputs, preserved
```

Prefer same-origin static serving with a small navigation module and an explicit route map. Keep the existing offline Explorer as a fallback through acceptance. Review the manifest as a release artefact with its source references, mode and limitation fields. The proposed directory stores only data approved for browser exposure.

## 8. Security and privacy

- Keep `SIM_TOKEN`, case tokens, model keys, OTPs and verification answers on the correct side of their existing boundaries. Exclude all such material from browser assets, requests, logs and source maps. Bundle no personal or transaction identifiers, timing-and-amount combinations tied to a customer, transcripts, raw audit or ledger data.
- Bind the companion to loopback, validate Host, use same-origin requests without permissive CORS, and pin the upstream host and route allowlist. Retain upstream timeouts, size limits and redirect rejection. Serve only explicit asset paths. Check schema and field bounds and fail closed on incompatible responses.
- Use local JS/CSS, a restrictive content-security policy, safe text rendering, bounded filters and no analytics or third-party resources. Keep status responses `no-store`. Exclude secrets and case data from storage, URL parameters and error responses.
- Review the manifest field by field. Use display labels and allowlisted event types. Keep browser fetches away from the simulator and OpenAI. Use links to established simulator screens rather than embedding sessions.
- Keep the companion read-only. The previous code review identified open stop, linkage and accounting gaps in the effect-capable A-04 path. Present these as open controls. A matching stage display or recorded proposal approval supplies no dispatch guarantee.

## 9. Phased roadmap, testing and acceptance

| Phase | Deliverable after approval | Acceptance |
|---|---|---|
| F1. Design foundation | Desktop-first shell, Overview with supported data, and placeholders for the seven remaining pages | Existing Explorer works. Overview shows policy version, Shadow stage count and hash-chain result when available. Missing, malformed or unreachable status clears live claims |
| F2. Evidence and analytics | Approved F2 scope: Overview and Evaluation & Analytics with six evidence tabs, reviewed manifest and charts. Separate Policy and System Status pages remain placeholders | Reconcile each displayed value and denominator to its input. Null fields stay unavailable. Keep recorded modes and latency clocks visible. Verify evidence hashes against the pre-change baseline |
| F3. Operations walkthroughs | Chat fixture playback, investigation timeline, reviewer evidence and audit walkthrough | Reproduce supported recorded steps from the selected sources. Verify the fixture and evidence labels, console links, audit-check scope and absence of mutation controls |
| F4. QA and demo integration | Keyboard and screen-reader smoke, desktop and narrow-view checks, release inventory and demo cue review | Keyboard operation and visible focus, legible data without colour, chart/table parity and sensible layout at narrow and desktop viewports. Inspect network/storage and asset payloads for secret or identifier leakage. Verify no proxying to raw logs, mutation or model routes. Re-run existing checks and Python regressions relevant to the companion. Keep assessment and paid dispatch outside UI acceptance |

Use the existing Node built-in checks for render, filtering and status-state coverage. Test the companion using fake upstream responses and reserved synthetic canaries. Verify direct access to unauthorised resource paths fails and an invalid Host is rejected. Run any later connected smoke against an approved local mock instance using only read-only status calls. Broader accessibility and cross-browser acceptance remain pending for later phases.

## 10. Demo value and grading priority

| Rank | Feature | Demo and grading rationale |
|---|---|---|
| 1 | Audit Trail and Investigation Explorer | A concrete verification → tool failure → safe handover story, with audit provenance. Strong rubric D/F/H and viva relevance |
| 2 | Overview and Evaluation | Show the measured practice, language, workload and load evidence with its scope. Supports FR-25/26 and rubric G/I/K/L |
| 3 | Policy and Governance | Quickly establish current policy and stage status, then connect to the CR-001 evidence. Supports rubric A/E |
| 4 | Reviewer Workspace | Explain observed priorities and proposal outcomes and why reviewer agreement remains unavailable. Supports rubric D/E |
| 5 | Chat Playground | Show one bilingual or attacker-resistance fixture and existing fallback behaviour. Supports rubric C/G/J and the custom frontend bonus |
| 6 | System Status | Confirm demo startup, explain stale status and model-mode provenance. Supports rubric H/I and demo reliability |

## F1 verification and user review

The existing companion now serves the F1 dashboard at `/dashboard/`, with the original Explorer retained at `/`. The F1 Overview uses a reviewed static projection of the A4/A8 practice results and the CR-001 fixture. Its live panel reads the existing `/status` projection. Model mode displays **Unavailable** because the endpoint omits it.

From the project root, start the companion on a free port. This command uses port 9021 and points to the earlier configured agent port 9018.

```sh
PYTHONPATH=agent_skeleton .venv/bin/python scripts/serve_evidence_frontend.py --port 9021 --agent-port 9018
```

Open [the F1 dashboard](http://127.0.0.1:9021/dashboard/). Chrome smoke checks passed at 1440×940 and 390×844, including navigation, placeholder rendering, menu Escape handling and disconnected → disposable mock → disconnected refresh. The real mock returned policy 1.0, eleven Shadow entries and a valid local chain. The disconnected view cleared those values and retained the saved evidence. HTTP checks passed for the legacy route, projected status, Host rejection, asset CSP, no-store and rejection of audit-export, unknown asset and mutation requests.

Both frontend Node checks passed. The F1 checker reconciled the manifest to the saved aggregates and verified malformed payload, partial stage and empty evidence handling. Two existing submission Python tests and companion compilation passed.

**F1 checkpoint.** Review the dashboard in the browser before authorising F2. The seven navigation placeholders mark future pages. Paid inference, official assessment, financial operations, stage changes and publication retain their existing approval gates.

## F2 verification and user review

F2 keeps the launch command and original Explorer route from F1. Overview separates Phase 4B.4 public practice, the later A4/A8 mock routing runs, fictional V2 classification, cumulative historical cost, the offline CR-001 fixture and current local agent status. Evaluation & Analytics includes AI Performance, Practice Sets, Load Testing, Security, CR-001 and API Cost. Each group identifies its cohort and source. Before-remediation load data exists only for 200 configured chats, so the 10, 50 and 100 baseline rows show Unavailable. The budget panel gives arithmetic headroom before buffers, with the RM1.10 assessment reserve displayed separately.

The companion serves only the two reviewed aggregate manifests, fixed frontend assets and the pre-existing status projection. `scripts/build_dashboard_evidence.py --check` regenerates the F2 aggregate projection in memory and compares it byte-for-byte with the served manifest. It reads author-written labels, evaluation summaries and the shared cost record. It emits aggregate counts, safe categories and estimates.

Chrome verification passed on desktop and mobile for all six tabs, keyboard tab navigation, chart rendering, the Reviewer Workspace placeholder, mobile layout and mock connectivity transitions. The HTTP smoke check confirmed Host rejection, no-store, CSP, the legacy route, the fixed status projection, and rejection of raw evidence, audit exports, arbitrary assets and mutation paths. Both Node frontend checks, two Python submission tests, the manifest comparison and companion compilation passed. Screenshots from the actual local dashboard were saved outside the repository. No new evaluation, inference or simulator action was needed.

**F2 checkpoint.** Review [Overview](http://127.0.0.1:9021/dashboard/) and [Evaluation & Analytics](http://127.0.0.1:9021/dashboard/#evaluation) before authorising another frontend phase.

### 13 December 2026 · Navigation cleanup

Removed the six unfinished destinations and their placeholder screen from the current release. Keep the future pages in this plan. Old dashboard fragments return to Overview. Chrome verified the two working destinations, six analytics tabs, legacy Explorer, and navigation at desktop and mobile widths.
