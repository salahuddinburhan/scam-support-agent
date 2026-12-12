# 03 — System architecture

## Component and trust boundary diagram
```mermaid
flowchart TD
  S[Opaque simulator and provided screens] -->|X-Sim-Token| HTTP[HTTP service]
  HTTP --> O[Case orchestrator]
  O --> V[Verification / local sensitive parsing]
  O --> P[Privacy minimiser]
  P --> M[OpenAI structured inference]
  M --> O
  O --> R[Deterministic risk / policy / stages]
  V --> G[Validated tool gateway]
  R --> G
  G -->|X-Case-Token| S
  O --> D[(SQLite case state)]
  G --> A[Audit chain and integrity anchor]
  R --> A
  G --> H[Human proposal / ticket via simulator]
  H --> S
  HTTP --> A
  HTTP --> R
```
Customer messages, model outputs and tool results are untrusted inputs. The model has no direct write authority, tokens, secrets or arbitrary tool execution. Human decisions originate in authorised simulator workflow or separately approved governance mechanism; customer text never authenticates staff.

## Proposed module allocation (names are design, not existing code)
| Module | Responsibility |
|---|---|
| `agent_skeleton/agent.py` | Existing MyAgent facade; dispatch, state machine, safe response and handover |
| `service.py` | Existing six HTTP routes and token check; strict validation and bounded load |
| `model.py` | OpenAI structured output, deadline, input/cached input/output usage where available, model version, typed failure. Bound output and send only necessary context. Use the lowest reasoning effort consistent with quality and safety. Paid calls follow the shared [API budget procedure](02_CONFIRMED_DECISIONS.md#api-budget-procedure). |
| `tools.py` | Existing simulator transport, no policy in raw wrappers; inaccessible directly to LLM |
| `verification.py` | Local OTP/answers, case-only status, extra step-up, attempts |
| `risk.py` | A2 factors, incident AR from distinct transactions, tier and band |
| `policy_engine.py` | A1–A8, O decisions, action/role/limit/stage checks, handover resolution |
| `gateway.py` | Tool allowlist, argument ownership, idempotency, audit-before-action, fail closed |
| `state.py` | SQLite transactions, per-case locks, cross-case daily counters, reservations |
| `governance.py`, `execution.py` | Persistent A6 evidence windows and kill switch. Named stage approval, recovery and hold execution accounting use isolated fixtures with no simulator dispatcher. |
| `audit.py`, `verify_chain.py`, `audit_checkpoint.py` | Global hash chain, JSONL export, standalone verifier and operator-sealed snapshot verification |
| `privacy.py`, `prompts/` | Data minimisation, local token map, versioned prompts |
| `policy/` | Versioned YAML, schema checks, plain language policy |
| `tests/`, `evaluation/` | Unit/integration/adversarial tests, sanitised measurements and reports |

## Turn flow
Authenticate and validate request; lock case; detect duplicate turn; inspect kill switch/faults; disclose AI and offer human on opening; handle explicit handover/security signals; collect minimal facts and verify locally before account disclosure/action; retrieve documented verified tools; calculate risk, amount, confidence and rules; select allowed proposal/action/handover; reserve limits atomically; audit intent, result and customer response; persist turn and usage. Unknown evidence is not invented. Do not hold locks across unrelated cases. Timeouts and model-off drill use safe fallback and human handover. Use sim_time for business clock and monotonic real time for latency. Do not conflate simulated and real minutes.

## State contract (proposed local schema, not simulator fields)
Case: case ID, language, turn, verification state, fact/evidence tokens, case type/confidence, AR, risk factors, proposed/executed action IDs, handover ID/status, response and policy/stage snapshots. Cross-case: protected stable customer token only if available through allowed interface, simulated day and committed/reserved hold counts/amounts. Separate audit records and token map; durable idempotency keys for holds/disputes/escalations, deduplicate proposals locally. Do not persist raw OTP; case tokens kept minimally and protected, not logged. Store amounts as exact decimal/cents; boundaries 100/1000/5000 go to higher tier.

## External API contract
`docs/interfaces.md` is authoritative. Inbound routes: POST `/message`, GET `/audit/export?case_id=`, GET `/audit/verify`, GET `/policy`, GET `/stages`, POST `/kill_switch` (dry_run changes nothing). X-Sim-Token on each call; reject 401. `/message` accepts case_id, case_token, language_hint, text, sim_time, turn, optional model_available; reply required, optional handover and usage. Returning handover ends chat; escalate can keep chat open for pending human response. Response within 60 s contract; 5/30 s URS targets. Outbound POST `/api/tools/<name>` with X-Case-Token only. Do not invent fields or endpoints. Inspect published docs for tool arguments, status and examples. No CORS required for provided frontend.

Model output schema is local design: language enum, case_type enum from FR-09, finite confidence [0,1], extracted facts with source references/unknowns, vulnerability/attacker signals, proposed intent. Reject invalid values, unknown keys and unsupported claims. Do not treat self-rated confidence as calibrated probability until measured. Generate bounded replies grounded in verified facts; post-check for secrets, promises and internal-rule disclosures. Fallback templates are safe and multilingual, not hard-coded scenario outcomes.

## Audit and reliability
Serialize global append and checkpoint atomically as far as storage permits. Before any action ensure audit available and integrity intact. Do not claim atomicity across remote action and local DB; if timeout leaves unknown outcome, reconcile with permitted evidence, no blind retry. On audit failure stop account actions and hand over via safe response; emergency local diagnostic (sanitised) is not a replacement for trusted audit. See G3–G7 in confirmed decisions for unresolved mechanisms.


Planning baseline: 10 December 2026. No implementation or test result is claimed. Original project files remain authoritative.
