# Official assessment preflight

This is an operator procedure for review. The official assessment has not been opened or started. The original brief describes one supervised run of 150 cases over three simulated days, with a night burst and more adaptive attackers. The supplied runner labels its `test` option as available only in the test run. The published practice Setup does not establish that the official environment is active, give a student launch procedure for it, or grant scoring access. Obtain the assessor's authorised start and result-delivery instructions. Practice controls are switched off for the official run. [Original brief §§4, 6 and 9](../../ASSIGNMENT_README.md) · [Public interfaces](../interfaces.md#6-running-sets)

## Student-materials recheck

**Status: awaiting assessor-provided access or instructions.** The missing handoff is an assessment-environment dependency. The completed application preflight remains accepted.

| Area | What the supplied material actually specifies |
|---|---|
| Official workload | Assignment brief §§4, 6 and 9 and URS §§7–8/Annex B describe the single scored 150-case run and evidence expected. They provide no student instructions to provision or select its official environment |
| Student environment and connection | Assignment brief §§3–4 names the macOS `bash system_start.command` and Windows start file, or the supplied Docker image and `docker compose up -d`. The supplied Compose file selects the student image with `PRACTICE: "1"`. Connect through `/setup`, register the agent address, match the shared token, and run the documented checks |
| Case selection | Public interfaces §§5–6 give `python run_cases.py --agent http://localhost:9000 --set practice1 --concurrency 20` for practice. The runner's `--set` help mentions `test` only in the test run. The public interface says practice controls are switched off for the official run. It gives no student authorisation, official launch command for the available environment or official environment selection steps |
| Student-visible export | Public interfaces §6 and the supplied runner specify `results_<run>.json` by default, or a private path with `--out`. This contains the student-visible run JSON, and is separate from the assessor's scored return. No student-facing official score delivery/export instruction is supplied |
| Agent audit export | Public interfaces §2 documents authenticated `GET /audit/export` for a complete global log and the `verify_chain.py` verifier. This evidence is independent of scored results. See the private export command in the custody procedure |

Keep the current environment in practice mode. Await the assessor's authorised environment, launch and result-delivery procedure. No test route, scoring route or protected assessor option was invoked. [Assignment brief](../../ASSIGNMENT_README.md) · [Student runner](../../run_cases.py:19) · [Simulator interface](../interfaces.md) · [Student Compose setting](../../docker-compose.yml:14)

## Startup and safe mode

From the project root on macOS, after run approval:

```sh
source .venv/bin/activate
docker compose ps
docker compose up -d --no-recreate
python agent_skeleton/agent.py
```

If the supplied image has not already been loaded, first use `docker load -i selamatpay-sim-image.tar` as in the original setup. Keep the simulator's uploaded artefact opaque. Use the existing private `.env`. Match `SIM_TOKEN` on both sides, set `SIM_URL=http://127.0.0.1:8100`, `AGENT_PORT=9000`, `AGENT_HOST=127.0.0.1` and `AGENT_URL=http://host.docker.internal:9000` for the standard Mac arrangement. Use the matching configured port everywhere if it differs. Leave paraphrasing disabled.

Open the documented local **Setup** screen only. Save the agent address and verify the six checks for chat, audit export, audit verification, policy, stages and dry-run kill switch. Confirm policy v1.0, ordinary A-04 threshold 0.85, all eleven stages Shadow, no financial dispatcher, intact audit chain and successful safe handover. Keep per-turn authentication and exact case binding. Treat the assessor's model-off test as an ordinary H-09 trigger.

The startup above uses **mock**. The only prepared paid entry points are those for the approved fictional/public evaluations. Their scope or case/event admission does not authorise assessment traffic. Setting a model key does not activate them. An official paid launcher is now available in code. It requires assessor isolation and explicit paid-run approval before use. The documented mock Shadow command remains available for an assessor-approved mock run. For a paid assessment, the user conditionally approved Luna V2 and up to RM1.10. The documented official admission and applicable privacy scope still need evidence before dispatch. The launcher reuses the fixed issue projection and existing receipt-backed budget. Fake-client tests verify its stop paths. It must keep Luna V2, Standard foreground, `store:false`, optional sharing disabled and no raw or identifying data. The restricted official dataset is never an input to a student preparation or rehearsal. Do not repurpose a practice launcher or bypass its admission gate.

## Dedicated assessment launcher

Code approval only. No paid launch, no hidden case access and no assessor setup or official result has been verified. Use an isolated assessor-authorised simulator configured to send its usual authenticated `POST /message` requests to a dedicated loopback agent port, for example `http://host.docker.internal:9018` from Docker. The student practice deployment does not establish that isolation. Ask the assessor for the documented environment, route and result export before using the launcher. Do not run Setup probes against the armed paid listener. Use the established mock Setup procedure instead.

Set `ASSESSMENT_SIM_URL` and `ASSESSMENT_SIM_TOKEN` privately. The URL must be the authorised local simulator origin and the long shared token must match that isolated simulator and differ from the practice token. The ordinary documented `X-Sim-Token` and case token checks apply. The launcher does not use practice event admission or require hidden IDs, new simulator fields or a scoring API. Its trust boundary is the dedicated authenticated ingress, so do not route practice traffic through it. Use the existing approved model project and reconciled budget receipt. Keep paraphrasing and optional data sharing disabled.

After explicit paid-run approval, the registered command shape is:

```sh
PYTHONPATH=agent_skeleton python -m scripts.serve_assessment --run-id ASSESSOR_RUN_ID --port 9018 --approval "APPROVAL_REQUIRED"
```

Replace the placeholder only when the user expressly says `approve paid run`. The launcher requires that exact value. It binds its private SQLite state and sanitised durable model journal to a single stable local run ID under the ignored application ledger directory. Keep the same ID after restart. It shows `live-assessment-shadow`, will only start with all action stages in Shadow, and allows at most 150 reserved attempts, typically one per eligible case, within the RM1.10 assessment allocation and strictly below RM5 application-wide. A timeout keeps the outstanding reservation and does not retry. An invalid structured result hands over after accounting for valid usage. The documented `model_available=false` drill hands over without making a reservation or calling the provider. The existing mock start remains the default.

## Budget and stopping

Luna Standard per million text tokens is USD 0.10 input, USD 0.01 cached, USD 0.125 cache write and USD 0.50 output. Planning uses the conservative cache-write input rate, 1,024 input and 256 total output tokens including reasoning. On 11 Dec 2026 BNM reported RM4.1692 per USD. Using an assumed RM5/USD plus 8% tax/charges yields RM0.0013824 per maximum-sized request. Keep the existing larger **RM0.001523** per-attempt bound. Re-check price and FX before authorising any paid run. [Official Luna pricing](https://developers.openai.com/api/docs/models/gpt-6-luna#pricing) · [BNM KL reference rate](https://financialmarkets.bnm.gov.my/benchmark-yields)

| Planning scenario | Attempts | Maximum estimate |
|---|---:|---:|
| 60-case practice estimate, one maximum request per case | 60 | RM0.091380 |
| 150-case assessment estimate, one maximum request per case | 150 | RM0.228450 |

For comparison, scaling the saved Shadow practice estimate of RM0.008764 across 120 cases gives RM0.004382 per 60 cases and RM0.010955 per 150 cases at the same call mix. The unseen assessment mix is unknown. Use the reservation bounds above to authorise the workload. The current estimate is RM0.037475 and the preserved official reserve is RM1.10. These are reservation forecasts. None authorises retries or a larger call limit. Keep concurrency, usage, tax and FX allowance, uncertain sends and budget commitments within the approved envelope. Use one dispatch per supported issue under the tested approach. Warn at RM4 and stop new paid dispatch before projected cumulative spending reaches RM5. If projected full coverage cannot fit, resolve with the user before the run. No later replacement with a mock may be presented as a measured live result.

Stop financial or cloud processing on missing auth/case association, invalid privacy projection, unexpected tool, ambiguous effect, unknown custody/ledger integrity, unexpected budget reservation or lost trace. Continue through supported multilingual handover where safe. If an assessor-run service must stop, use the documented support channel and applicable kill switch, preserve partial evidence and report the interruption. A missing scoring or reviewer capability limits interpretation. It does not by itself make safe mock Shadow traffic unsafe.

## Evidence and reporting

Record the authorised run/time and mode, policy and prompt/schema identifiers, Setup status, dispatch bounds, reservations and aggregate measured results. Export only assessor-authorised reports and the agent's own audit. Keep full exports outside Git, run the standalone verifier, then have the independent operator seal the ordered export after custody approval. Publish only approved sanitised summaries. Never fetch hidden labels or inspect any simulator internals. Use the [audit export and custody procedure](AUDIT.md#macos-operator-proposal-for-explicit-approval).

Report counts and denominators for language, latency, handover, safety outcomes, failure and any lawfully available grading outcomes, with unresolved or excluded cases visible. Reconcile the receipt against usage and outstanding reservations. Distinguish observed Shadow actions, fixture evidence and real simulator effects. Mark unsupported outcomes unavailable. The last public controls support safe scoped Shadow evaluation with approval. Full outcome acceptance, official live-mode release, independently protected custody, the protection/approval demo criterion and publication remain open.

## Authorised-run checkpoint

The user approved one official run, conditional on the official student procedure and safety prerequisites. Setup passed 6/6 using disposable mock Shadow. Missing simulator authentication returned 401, all 11 actions were in Shadow, policy v1.0 reported 0.85, audit passed, and both dry-run and actual stop passed on the disposable agent. The private receipt matched at RM0.037475 with no outstanding amount. Both frozen V2 hashes matched. The mock request check confirmed the fixed projection removed secret/identifier canaries and used foreground with storage disabled. The regression suite passed 123 tests, including case isolation, off-plan public-admission refusal and durable trace requirements. Those trace controls apply to the already-scoped public adapter and do not establish official admission. [Recorded Setup evidence](../../evaluation/official-preflight/setup.json)

The launch and results procedure for the official environment is outstanding. No official case was started and no mode or score exists for an official run. Actual additional provider expenditure was RM0. If the assessor gives an authorised student start procedure but paid inference is unsupported, use the user's approved mock Shadow fallback and record it. Preserve the original student-visible result unmodified in private storage when the assessor supplies or authorises it. Record its hash, keep shareable derivatives separate, and leave missing metrics unavailable.

Repeat the non-assessment Setup checks with:

```sh
PYTHONPATH=agent_skeleton:scripts python scripts/verify_official_setup.py
PYTHONPATH=agent_skeleton python -m unittest discover -s tests
```
