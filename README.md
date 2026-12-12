# SelamatPay scam and payment support agent

A Python support agent for the fictional SelamatPay wallet. It talks with customers in English, Malay or Manglish, verifies identity, checks masked account evidence and hands cases to staff. The default runtime uses a local mock model and starts every action in Shadow.

The lecturer's instructions are preserved in the [original assignment brief](ASSIGNMENT_README.md), [URS and annexes](capstone4_user_requirements.docx), [grading criteria](GRADING_CRITERIA_STUDENT.md) and [simulator contract](docs/interfaces.md).

## What works

- Authenticated chat, case isolation and replay, local verification, masked reads, safe replies and audited handover.
- A deterministic policy engine, per-action Shadow state, a kill switch, JSONL audit export and independent-verifier tooling.
- A structured GPT-6 Luna V2 adapter evaluated on 90 authored fictional cases and on the separately approved public Shadow workflow. Ordinary startup remains mock.
- Incident-level risk scoring, financial dispatch and operational named reviews remain gated pending authoritative evidence. A fixture tests eligibility without moving funds.

## Architecture

The chat enters through the authenticated HTTP service. A case-bound gateway handles documented verification and reads. Only an approved fixed, non-identifying issue phrase can reach the optional model adapter. Local Python enforces policy and prepares safe replies. [Full architecture and module map](docs/submission/ARCHITECTURE.md)

## Run locally

Requirements are Python 3.10 or later and Docker Desktop on Windows or macOS. The source uses Python's standard library. There is no package installation step. The [original simulator setup](ASSIGNMENT_README.md#3-start-the-simulator) covers Apple Silicon emulation and the provided start files.

From the project root on macOS:

```sh
python3 -m venv .venv
source .venv/bin/activate
# First setup only. Keep an existing .env.
cp -n .env.example .env
```

On Windows create the venv with `py -3 -m venv .venv`, use `.venv\Scripts\Activate.ps1` in PowerShell, and copy the example only if `.env` is absent. Set `SIM_TOKEN` in `.env` to a private random value shared by this local simulator and agent. Leave the model key and paraphrasing settings blank for mock use. Never publish `.env`.

Start the simulator with the lecturer-provided image in the project root:

```sh
docker load -i selamatpay-sim-image.tar
docker compose up -d
python agent_skeleton/agent.py
```

Open [Setup](http://localhost:8100/setup), register `http://host.docker.internal:9000` and run the connection check. If `AGENT_PORT` changes, use that port in both settings. The normal Windows/macOS agent binds loopback. This project does not distribute the simulator image.

### Model mode

The normal command uses `MockModel` even if a key exists. Local tests require no key or simulator. The separately authorised public evaluation used a scoped `LivePublicTriage` runner, `gpt-6-luna` V2, Standard foreground requests and `store:false`. For an approved live run, the runner reads the locally authorised `MODEL_API_KEY` and an optional `OPENAI_PROJECT_ID`. It also requires a receipt-bound application budget, approved payload scope and explicit run approval. No simulator record, raw conversation or identifier is included in the approved model payload. [Public privacy and live configuration](evaluation/phase4b3/privacy.md) · [Saved practice run procedure](evaluation/phase4b4/README.md#evidence-and-reproduction)

## Test and reproduce

```sh
PYTHONPATH=agent_skeleton python -m unittest discover -s tests
python -m compileall -q agent_skeleton scripts tests
PYTHONPATH=agent_skeleton python scripts/compare_cr001.py
PYTHONPATH=agent_skeleton python scripts/audit_submission_demo.py
```

PowerShell users can set `$env:PYTHONPATH = "agent_skeleton"` before running those commands without the inline assignment. The two scripts above run locally and do not start simulator cases.

<a id="6-what-the-practice-sets-are"></a>
## Evaluation

- [Public Shadow practice comparison](evaluation/phase4b4/README.md) records 60/60 completed in each set, 29 completed masked checks, audit and reviewer timing, limitations and sanitised evidence. Public results did not establish labelled protection, wrongful hold rates or correct handovers.
- [Fictional V2 evaluation](evaluation/phase4b2/README.md) records 88/90 intent predictions and 16/18 attacker signals, separately from the consequences of actually handling an attacker.
- [Synthetic load and failure evidence](evaluation/phase4a/remediation/README.md) records 200/200 two-turn mock chats at measured overlap. Tool-backed capacity remains unverified.
- [Offline CR-001 decision](evaluation/cr001/README.md) documents the paired 0.85/0.80 experiment and the recommendation to retain v1.0. This is an eligibility comparison.
- [Consolidated evaluation and costs](docs/submission/EVALUATION.md) lists evidence by grading area, supported measurements and unavailable metrics.

## Policy, security and audit

Use the [plain-language policy and O1–O11 decisions](implementation_plan/04_BUSINESS_POLICY.md), [machine-readable policy](agent_skeleton/policy/v1.yaml) and [traceability matrix](implementation_plan/15_REQUIREMENT_COMPLETION.md). Chat messages and model output confer no staff authority. Case tokens, OTPs, customer identifiers and transaction records stay local. Optional provider data sharing is disabled under the approved evaluation arrangement. The standard retention assumption and the unverified effective project setting are recorded in the privacy review.

[Audit walkthrough and operator procedure](docs/submission/AUDIT.md) reconstruct a verified read failure and handover from retained sanitised evidence. To check a complete, globally ordered export using the documented standalone contract:

```sh
python agent_skeleton/verify_chain.py FULL_EXPORT.jsonl
```

[Time-saved worksheet](docs/submission/TIME_SAVED.md) separates agent latency, simulated reviewer waiting, human processing and sensitivity scenarios. The observed application cost was approximately RM0.000073 per public Shadow case, or RM1.46 for 20,000 cases at the same measured mix. [Cost basis and sources](evaluation/phase4b4/README.md#usage-and-reconciliation)

## Improvement plan

Prioritise a secure verified transaction selection or receipt-reference workflow, because reliable incident association determines whether a protective action is justified. Follow it with protected operator custody, attributable approvals and dispatch reconciliation. For SelamatPay operations, separate urgent and routine night queues and measure review time before claiming staffing savings. A queue redesign cannot waive mandatory handovers. The [submission checklist](docs/submission/CHECKLIST.md) lists work, effort, evidence and dependencies.

## Demo video

[Recording script and walkthrough](docs/submission/DEMO.md) are ready. Recording, licence selection and public submission remain pending. [Optional local frontend and bonus evidence](docs/submission/BONUS.md).

Codex helped implement and review the agent, tests, evaluation tooling and documentation. The student should verify this disclosure against their actual Claude Code use and be able to explain all submitted work.
