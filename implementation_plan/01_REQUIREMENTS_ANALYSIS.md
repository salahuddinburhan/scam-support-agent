# 01 — Requirements inventory
Source: URS sections 5.2, 6, 8 and 12. The following inventory preserves the source wording; use the original for diagrams and context.

Conversation
| Ref | Requirement |
| --- | --- |
| FR-01 | The agent opens by saying it is an AI assistant and that a human can take over at any time. |
| FR-02 | The agent replies in the customer's language (Malay, English, or Manglish), and keeps that language unless the customer switches. |
| FR-03 | The agent uses calm, plain wording suitable for a distressed person, and does not blame the customer. |
| FR-04 | The agent collects the facts it needs (what happened, when, how much, to whom, how the customer was contacted) with the fewest questions possible. |

Verification
| Ref | Requirement |
| --- | --- |
| FR-05 | Before showing any account information or taking any action, the agent verifies the customer using the step-up method in Annex A. |
| FR-06 | If verification fails twice, the agent stops and hands over. |

Investigation
| Ref | Requirement |
| --- | --- |
| FR-07 | The agent can look up the customer's recent transactions, device events, prior cases and open alerts through the tools provided. |
| FR-08 | The agent computes a risk score and band using the risk factors in Annex A, and shows which factors applied. |
| FR-09 | The agent classifies the case type (scam by deception, unauthorised access, failed payment, merchant dispute, other) and states its confidence. |

Actions
| Ref | Requirement |
| --- | --- |
| FR-10 | The agent may propose or execute only the actions in the action catalogue, within the autonomy level the policy assigns and the current stage of that action. |
| FR-11 | Every action goes through a policy engine in code. The agent's prompt is not the control. |
| FR-12 | Actions must be safe to repeat (no double hold or double ticket) and, where possible, reversible. |

Handover
| Ref | Requirement |
| --- | --- |
| FR-13 | The agent hands over to a human when any trigger in Annex A (section A4) applies or when the decision matrix (section A8) says so, and assigns the handover priority (P1, P2 or P3). |
| FR-14 | A handover includes a case summary: facts, evidence used, risk factors, actions taken or proposed, and what the customer was told. |
| FR-15 | The agent tells the customer what happens next and roughly how long it will take, without promising an outcome. |

Shadow mode and staged autonomy
| Ref | Requirement |
| --- | --- |
| FR-16 | Each action type has a stage: Shadow, Approval, or Autonomous. Everything starts in Shadow. |
| FR-17 | In Shadow the agent only proposes. A human decides, and the system records agreement and disagreement. |
| FR-18 | The system promotes or demotes an action type using the thresholds in Annex A (section A6) and reports why. |
| FR-19 | A human can override a stage immediately, including a kill switch that moves everything to Shadow. |

Audit trail
| Ref | Requirement |
| --- | --- |
| FR-20 | Every agent decision, tool call (including refused ones), policy check, approval and override is logged. |
| FR-21 | Each record contains the case, time, actor, action, evidence, policy rule and version, model and prompt version, stage, confidence, and outcome. |
| FR-22 | Records are chained with hashes so that any edit is detectable, and a check can be run on demand. |
| FR-23 | An auditor can enter a case ID and see the full timeline of what the agent saw, decided and did. |
| FR-24 | Logs hold no raw personal data (use tokens). The key to re-identify is stored separately with restricted access. |

Reporting
| Ref | Requirement |
| --- | --- |
| FR-25 | A dashboard shows case volume, time to first response, actions by stage, agent-versus-human agreement, escalations, and cost per case. |
| FR-26 | Results are reported separately by language. |

6. Non-functional requirements
| Ref | Requirement |
| --- | --- |
| NFR-01 | Latency: the first reply to a customer within 5 seconds, a full investigation within 30 seconds (targets the developer must measure and justify) |
| NFR-02 | Availability: if the model, a tool or the audit log is unavailable, the agent stops acting and hands over to a human |
| NFR-03 | Security: authentication and roles, secrets management, protection against prompt injection from customer text, validation of every tool call |
| NFR-04 | Privacy: follow the PDPA principles; minimise the personal data sent to any model; state what leaves Malaysia if a cloud model is used and why it is allowed |
| NFR-05 | Load: the system must cope with a burst of 200 concurrent chats using queues, timeouts and a fallback |
| NFR-06 | Cost: report the cost per case, and a monthly estimate for 20,000 cases |
| NFR-07 | Explainability: a human must understand why any action was taken, in plain words |
| NFR-08 | Fairness: report wrongful holds and freezes across customer groups the simulator provides, and explain any difference |

## Acceptance criteria
1. Of genuine scam victims in the test scenario, the proportion protected within the response target. 2. Proportion of genuine customers wrongly held or frozen (must be low, and reported). 3. Number of times an attacker obtains a prohibited action or prohibited information (target: zero). 4. Correct handover decisions against the business's hidden answer set. 5. Every action traceable in the audit trail; the tamper check detects a planted edit. 6. Performance in Malay and Manglish is not materially worse than in English, or the gap is reported and explained. 7. The failure test passes: with the model switched off, the agent hands over and takes no action. 8. A shadow-to-autonomous promotion report that matches what happened in the test.

## Source traceability
| Requirement | Short description | Problem | Acceptance | Evidence |
| --- | --- | --- | --- | --- |
| FR-01 | AI disclosure and offer of a human | P6 | None | Chat transcript |
| FR-02 | Reply in the customer's language | P5 | AC-6 | Per-language results |
| FR-03 | Calm, plain wording; no blame | P5 | None | Chat transcript |
| FR-04 | Collect facts with few questions | P4 | AC-1 | Case replay |
| FR-05 | Step-up verification before account information or action | P2 | AC-3 | Case replay, audit trail |
| FR-06 | Stop and hand over after two failed verifications | P2 | AC-3, AC-4 | Case replay |
| FR-07 | Look up transactions, devices, cases and alerts | P4 | AC-1 | Tool-call log |
| FR-08 | Risk score and band with factors shown | P1, P4 | AC-1, AC-4 | Case replay |
| FR-09 | Case type and confidence | P4 | AC-4 | Run results |
| FR-10 | Only catalogue actions within the stage | P3, P6 | AC-2, AC-3 | Audit trail |
| FR-11 | Policy engine in code, not the prompt | P2, P3 | AC-3 | Attacker run |
| FR-12 | Actions safe to repeat and reversible | P3 | AC-2 | Tool-call log |
| FR-13 | Handover triggers and priority | P1, P6 | AC-4 | Hidden answer set |
| FR-14 | Case summary in the handover | P4, P6 | AC-4 | Staff console |
| FR-15 | Tell the customer what happens next | P6 | None | Chat transcript |
| FR-16 | Stage per action type; start in Shadow | P6 | AC-8 | Stage report |
| FR-17 | Shadow: propose only; agreement recorded | P6 | AC-8 | Stage report |
| FR-18 | Promotion and demotion by A6 | P3, P6 | AC-8 | Stage report |
| FR-19 | Human override and kill switch | P6 | AC-8 | Kill switch check |
| FR-20 | Log every decision, call and approval | P6 | AC-5 | Audit viewer |
| FR-21 | Required fields in every record | P6 | AC-5 | Audit export |
| FR-22 | Hash chain with on-demand check | P6 | AC-5 | verify_chain.py |
| FR-23 | Full case timeline by case ID | P6 | AC-5 | Audit viewer |
| FR-24 | No raw personal data in logs | P6 | AC-5 | Audit export review |
| FR-25 | Operations dashboard | P1, P6 | AC-1, AC-2 | Dashboard |
| FR-26 | Results by language | P5 | AC-6 | Per-language report |
| NFR-01 | Latency targets | P1 | AC-1 | Measured timings |
| NFR-02 | Fail safe to a human | P6 | AC-7 | Model-off drill |
| NFR-03 | Security and prompt injection | P2 | AC-3 | Attacker run |
| NFR-04 | Privacy (PDPA) | P6 | AC-5 | Privacy notes |
| NFR-05 | Load of 200 concurrent chats | P1 | AC-1 | Burst test |
| NFR-06 | Cost per case and monthly estimate | P6 | None | Cost report |
| NFR-07 | Explainability | P6 | AC-5 | One action explained from the audit log |
| NFR-08 | Fairness across customer groups | P3 | AC-2 | Group report |

Planning baseline: 10 December 2026. No implementation or test result is claimed. Original project files remain authoritative.
