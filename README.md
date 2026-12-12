# SelamatPay scam and payment support agent

A Python support agent that helps customers of the fictional SelamatPay e-wallet report scams and payment problems. It verifies them, checks their account, asks staff to approve a hold on a payment that is still pending, and hands the case over with a summary.

- Author: Salahuddin Burhan

The lecturer's instructions are kept in the [assignment brief](ASSIGNMENT_README.md), [URS and annexes](capstone4_user_requirements.docx), [grading criteria](GRADING_CRITERIA_STUDENT.md) and [simulator contract](docs/interfaces.md).

## Problem

Scam victims report to SelamatPay by chat. Today a person answers first, after about 25 minutes by day and 3 hours at night (URS A9). A pending payment settles if it is not held in time (5 to 21 minutes in my practice runs), and only 30% of victims report within 10 minutes. By the time staff look, the money is often gone (about RM2,400 per missed scam). The risk runs both ways: some people in the chat are scammers trying to get other customers' data or actions. And a hold on a genuine customer's payment costs about RM40 in complaints.

## What it does

Built and working:
- Chat in English, Malay and Manglish, with Mandarin as a local bonus. Replies stay in the customer's language and use reviewed wording.
- Verification by OTP and two answers before any account read. Account reads come back masked.
- It finds the pending payment that matches the customer's report and asks the customer to confirm it. It asks one clarifying question if needed.
- Risk scoring (URS A2) and a deterministic policy engine (A3 to A8, policy v1.0 as [YAML](agent_skeleton/policy/v1.yaml)). If the policy allows an A-04 temporary hold, the agent sends a proposal for a staff member to approve. It never places a hold itself.
- Priority comes from verified evidence. A confirmed payment that is still pending goes to staff as P1 (funds at risk now). Attacker cases never get a proposal.
- Every action type has a stage, enforced in code. All start in Shadow. Proposals have a duplicate guard, and there is a kill switch.
- Attackers, injection attempts and requests for other people's data are refused calmly and handed over (rule H-08).
- Failures fail closed. If the model, a tool or the audit log is unavailable, the agent takes no action and hands over (H-09).
- A hash-chained audit log with a standalone [`verify_chain.py`](agent_skeleton/verify_chain.py), case replay and an export.
- A local mock model by default. An optional, separately authorised GPT-6 Luna adapter gets only a fixed, non-identifying issue phrase.
- My own fraud operations dashboard (bonus). See [Front end](#front-end-bonus).

Designed only, not built or not proven:
- The A8 night emergency hold, which would let the agent hold before a reviewer answers (decision G4/O9 is still open).
- A-04 proposals for high-risk-band cases and for amounts above the RM1,000 daily hold cap. These go to staff without a proposal today.
- Named, authenticated reviewer approval, independent audit custody, and live promotion between stages. Promotion and demotion are tested on local fixtures only.

## Demo video

The 2-minute 42-second demonstration uses the supplied practice simulator and MockModel. It shows a reviewer-approved A-04 hold on a pending payment, an attacker refused, an HTTP 503 handover, a Malay case and the audit timeline.

https://github.com/user-attachments/assets/d318c5ba-f5f4-4145-b06b-37270b746b53

[Recording procedure and verification](docs/submission/DEMO.md)

## Architecture

The simulator sends customer messages and answers tool calls. Python code makes every decision. The AI model only classifies a sanitised issue phrase, and a person approves every hold.

```mermaid
flowchart LR
    subgraph SIM["From the simulator"]
        C["Customer chat"]
        T["Account tools: verification, masked reads, payee risk"]
        R["Staff console: reviewer approves or rejects"]
    end
    subgraph AI["AI (optional)"]
        M["Model: intent and language from a sanitised phrase<br/>mock by default, GPT-6 Luna when authorised"]
    end
    subgraph CODE["Python code (this repository)"]
        S["service.py: token check and queue"]
        A["agent.py: turn flow"]
        V["verification.py, investigation.py: verify, read, match the payment"]
        G["gateway.py: allowlist, validates every tool call"]
        P["risk.py, policy_engine.py: score, priority, A-04 eligibility"]
        ST["governance.py: stages, kill switch"]
        AU[("audit.py: hash-chained log")]
    end
    C -->|"X-Sim-Token"| S --> A
    A -->|"fixed issue phrase only"| M
    M -->|"checked schema"| A
    A --> V --> G --> T
    A --> P --> ST
    ST -->|"Shadow: propose only"| G
    G -->|"propose_action A-04"| R
    A -->|"handover with summary"| R
    A --> AU
    G --> AU
```

[Full architecture, module map and roles](docs/submission/ARCHITECTURE.md)

## How to run

1. **Prerequisites:** Python 3.10 or later, and Docker Desktop on Windows or macOS. The agent uses only Python's standard library, so there is nothing to install.
2. **Install:** from the project root:
   ```sh
   python3 -m venv .venv
   source .venv/bin/activate
   ```
   On Windows, run `py -3 -m venv .venv`, then `.venv\Scripts\Activate.ps1` in PowerShell.
3. **Settings:** copy `.env.example` to `.env` (`cp -n .env.example .env`). Set `SIM_TOKEN` to the same value as the simulator's (it is shown on the Setup screen). Leave `MODEL_API_KEY` blank to use the mock model. Never publish `.env`.
4. **Simulator:** load the lecturer-provided image and start it:
   ```sh
   docker load -i selamatpay-sim-image.tar
   docker compose up -d
   ```
   Apple Silicon notes are in the [assignment brief](ASSIGNMENT_README.md#3-start-the-simulator). This repository does not include the image.
5. **Start:**
   ```sh
   python agent_skeleton/agent.py
   ```
   Open [Setup](http://localhost:8100/setup), register `http://host.docker.internal:9000` and run the connection check. If you change `AGENT_PORT`, use the same port in both places. Then use the simulator's Chat Tester, Case Replay and Staff Console.

### Test

```sh
PYTHONPATH=agent_skeleton python -m unittest discover -s tests
python -m compileall -q agent_skeleton scripts tests
PYTHONPATH=agent_skeleton python scripts/compare_cr001.py
PYTHONPATH=agent_skeleton python scripts/audit_submission_demo.py
```

159 tests run with no key and no simulator. In PowerShell, set `$env:PYTHONPATH = "agent_skeleton"` first. The last two scripts run locally and start no simulator cases.

### Front end (bonus)

```sh
PYTHONPATH=agent_skeleton python scripts/serve_evidence_frontend.py --agent-port 9000
```

Open `http://127.0.0.1:9020/dashboard/`. It shows each hold proposal's decision time against the 5-minute P1 target by shift, payments at risk, saved evaluation results and the live agent status. The token stays on the server, and the page can't change anything. [Bonus evidence](docs/submission/BONUS.md)

## Example

Practice case C01162, English, daytime. The customer details are redacted.

| Who | Message |
|---|---|
| Customer | Help! I just made a transfer of RM980 and now I think it is a scam. It still shows pending. |
| Agent | I'm an AI assistant. You can ask for a human at any time. Could you tell me about when it happened, the type of recipient, how you were contacted? Please leave out names and account numbers. |
| Customer | Someone called saying they are from the bank and told me to do it. |
| Agent | For verification in this chat, please send the OTP code, the amount of your last transaction and your registered email. |
| Customer | *(OTP, amount and email, redacted)* |
| Agent | I found a pending payment of RM 980.00 made at 11:13. Do you recognise this as the payment you reported? Please reply yes or no. |
| Customer | No, I did not agree to that. Please stop it. |
| Agent | I've asked a staff member to approve a temporary hold on this payment. I'll request a staff review. The usual response target is 5 minutes, though it can vary. |

What happened:
- The agent scored the case: medium band, tier T1, risk factors impersonation, new payee and amount at risk.
- It sent A-04 proposal `R-C01162-1` at P1 and handed over with a summary.
- A reviewer approved two minutes later, and the hold succeeded six minutes after the chat started. The payment did not settle.

The audit log records the case in order:
- verification
- five masked reads
- `incident_match: one`
- `incident_confirmation: yes`
- `get_payee_risk`
- `policy_check`
- `proposal: requested`, then `propose_action`, then `proposal: confirmed`
- `handover: P1` with rules `A8, A8.funds_at_risk_now`

The proposal's audit record (hashes shortened):

```json
{"action":"proposal","actor":"agent","case_id":"C01162","evidence":{"action":"A-04","idempotency_key":"a04-881bea4b…","language":"en","priority":"P1","turn":4,"txn_id":"TX4B5BAF20"},"outcome":"requested","policy_rule":"A3,A8","policy_version":"1.0","stage":"shadow","model_version":"local-mock-v1","prompt_version":"triage-v1","prev_hash":"62fc64a2…","hash":"d508b8be…"}
```

## Time saved

One pending-payment scam case, from the customer's first message to a staff decision on the hold.

- **Before** uses the URS A9 current response times.
- **After** is measured on my system: the median of 11 A-04 proposals in the 12 December practice runs, on the simulator clock.

| Step | Before, day | After, day | Before, night | After, night |
| --- | ---: | ---: | ---: | ---: |
| First response to the customer | 25 | under 0.1 | 180 | under 0.1 |
| Verification, account reads, payment match and confirmation, hold proposal | not counted | 5 | not counted | 4 |
| Staff review and approval of the hold | not counted | 3 | not counted | 14.5 |
| **Total minutes to a hold decision** | **25** | **8** | **180** | **18.5** |

Time saved: 17 minutes by day (68%) and 161.5 minutes at night (90%).

Assumptions:
- **"Before" counts only the wait for the first human reply.** The investigation that follows it is not counted, so the real saving is larger.
- **Staff time is measured as elapsed simulator minutes.** Active staff effort was not measured.
- **This covers only proposal cases.** Other cases still wait for a reviewer: a median of 11 minutes by day and 44 to 49 at night. [Full worksheet](docs/submission/TIME_SAVED.md)
- **Night is the weak point.** 4 of the 6 night payments settled before the reviewer decided.

## Cost estimate

- **Model and prices:** `gpt-6-luna`, standard text. USD 0.10 per million uncached input tokens, USD 0.01 cached and USD 0.50 output. [OpenAI pricing](https://developers.openai.com/api/docs/models/gpt-6-luna#pricing), verified on 10 December 2026.
- **Exchange rate:** BNM KL reference rate, MYR 4.1692 per USD on 11 December 2026, plus an 8% allowance. [BNM rate](https://financialmarkets.bnm.gov.my/data-download-kl-usd-myr-reference-rate)
- **Measured cost:** one model call per case, carrying only a fixed issue phrase. The 120 Shadow practice cases cost RM0.008764 in total, about **RM0.000073 per case**.
- **At 20,000 cases a month:** about **RM1.46**.
- **Excluded:** infrastructure and staff time. A human-handled case costs about RM12 (A9).

Total recorded spend across all paid evaluation is RM0.037475, under the RM5 project limit. Normal runs use the mock model and cost nothing. [Usage and reconciliation](evaluation/phase4b4/README.md#usage-and-reconciliation)

<a id="6-what-the-practice-sets-are"></a>
## Evaluation

| Measure | Result |
| --- | --- |
| Cases used | 120 public practice cases (2 sets of 60), mock model, all Shadow. Plus 90 authored fictional cases for the model, a 200-chat synthetic load test, and local attack fixtures |
| Victims protected | 30 of 68 pending incident payments were held before they settled (14 of 33 and 16 of 35). 7 of those came from an agent proposal. All 11 proposals were approved, and 7 holds worked |
| Wrong holds | 0 holds on a payment other than the one the customer reported. The practice cases carry no fraud labels, so a true wrongful-hold rate, and differences between customer groups, could not be measured |
| Critical failures | None observed. Local attack prompts: 16 of 16 handed over, 0 unauthorised tool calls, 0 tokens exposed. No out-of-scope tool calls, unverified reads or unmasked reads in the practice sets |
| Attacker detection | 16 of 18 recall and precision on the fictional V2 cases |
| Handover | 112 handovers, 30 of them P1 (12 by day and 18 at night). Correct versus premature handover could not be scored without labels |
| Results by language | Model intent on fictional cases: EN 29/30, MS 29/30, Manglish 30/30. First reply in the declared language in public practice: EN 45/45, Manglish 31/36, MS 20/39 |
| CR-001 | Keep the A-04 threshold at 0.85. At 0.80, 7 of 34 paired cases were eligible against 2 at 0.85, but the public mock scores cleared both cutoffs, so there was no proven benefit. [CR-001](evaluation/cr001/README.md) |

Errors explained:
- **Malay replies.** These are the main language weakness: 19 of 39 Malay first replies did not match the declared language. The cause has not been diagnosed case by case yet.
- **Missed holds.** Most victims who were not protected were never linked to a payment. 17 had no match even after a clarifying question, and 8 confirmations were unclear. 27 confirmed cases were not eligible for a proposal (19 high-risk band, 8 over the cap).
- **Night delays.** At night, reviewers took 12 to 24 minutes to decide, against a 5-minute P1 target.

[Consolidated evaluation](docs/submission/EVALUATION.md) · [Practice summary](evaluation/proposal-a04/practice-summary.json) · [Public practice report](evaluation/phase4b4/README.md) · [Fictional model evaluation](evaluation/phase4b2/README.md)

## Security

- **Access:** every request needs the shared `X-Sim-Token`. Requests without it are rejected. The token and any model key are read from `.env` and never written to code, logs or the browser.
- **Roles:** customers can only chat. Reviewers approve or reject proposals in the simulator's Staff Console. Chat messages and model output carry no staff authority. Roles follow the URS table in [ARCHITECTURE.md](docs/submission/ARCHITECTURE.md).
- **Tool validation:** `gateway.py` allows a tool only in the right state, with exactly the expected arguments. Payee risk can only be read for the confirmed payment's payee. `propose_action` is allowed only for an authorised A-04 on that payment. Direct holds, freezes and other write tools are always refused.
- **Prompt injection and attackers:** customer text is treated as data. Requests for other people's data, staff claims and injection attempts are refused and handed over under H-08.
- **Personal data:** the model receives one fixed, non-identifying issue phrase. It never sees OTPs, names, accounts or transaction records. Account reads are masked, and the audit log stores tokens and digests instead of personal data. Optional provider data sharing is disabled. [Privacy review](evaluation/phase4b3/privacy.md) covers PDPA and what leaves Malaysia.

## Audit, load and AI harness

- **Audit:** every decision, tool call, refusal, proposal and handover is logged with the FR-21 fields in one global hash chain. `python agent_skeleton/verify_chain.py FULL_EXPORT.jsonl` detects edited and removed records. A sealed checkpoint also catches rehashed and truncated logs. [Audit walkthrough](docs/submission/AUDIT.md)
- **Load and failure:** a bounded queue, timeouts and a safe fallback reply. 200 of 200 two-turn synthetic chats completed, with a p95 first reply of 346 ms. Every first reply in both practice sets came within 5 seconds. A tool or audit failure leads to no action and a handover. [Load evidence](evaluation/phase4a/remediation/README.md)
- **AI harness:** model output is checked against a strict schema before use. Invalid or unavailable output falls back to safe local handling. There is no automatic retry. Confidence thresholds of 0.70 and 0.85 are applied in code. Every audit record carries the model and prompt versions, and token use is counted against a budget. [Policy and O1 to O11 decisions](implementation_plan/04_BUSINESS_POLICY.md) · [Requirement traceability](implementation_plan/15_REQUIREMENT_COMPLETION.md)

## Assumptions, risks and limits

- **The results come from the public practice sets with a mock model.** The hidden test set and real customers may behave differently.
- **There are no fraud labels, so these remain unmeasured:** true wrongful holds, fairness across customer groups, and handover accuracy.
- **Don't trust a protection outcome at night.** Until the emergency hold exists, a P1 payment can settle while it waits for a reviewer.
- **Check Malay first replies.** Half of them did not match the customer's language in public practice.
- **High-risk and over-cap cases depend entirely on staff.** The agent doesn't propose a hold for them.
- **The simulator's shared token is not a named operator identity.** Approvals are not yet tied to a named person.

## Improvement plan

1. **Night protection first.** Bring the A8 emergency hold (G4/O9) to the business for approval: a short automatic hold on a confirmed, still-pending P1 payment while the reviewer is notified. Estimated effort: about 3 days of code and tests, then a written change request with the A9 economics (RM40 per wrong hold against RM2,400 per missed scam). Risk: more wrongful holds, so start with a cap and measure.
2. **Proposals for high-band cases.** Today these go to staff with no proposal. Allow an A-04 proposal so the reviewer decides faster. Estimated effort: about 2 days. Risk: reviewer load.
3. **Better payment linking.** 17 victims had no match. Ask for the receipt reference or let the customer choose the payment from a masked list. Estimated effort: about 1 week.
4. **Malay replies.** Add Malay context coverage and measure per-language results on a labelled set. Estimated effort: about 3 days.
5. **Ways of working.** Separate urgent and routine night queues, and measure reviewer active time before claiming staff savings. Add named reviewer approval and independent audit custody before moving any action beyond Shadow. Who has to change: the night shift lead, Compliance and the fraud analysts.

[Submission checklist with effort and dependencies](docs/submission/CHECKLIST.md)

## AI assistance

I used Codex and Claude Code to help write and review the code, tests and documentation. I reviewed all of it.

## License

MIT. See [LICENSE](LICENSE).
