# Architecture and trust boundaries

```mermaid
flowchart TD
    C["Customer and provided simulator screens"] -->|"X-Sim-Token"| S["service.py · HTTP authentication and bounded queue"]
    S --> A["agent.py · deterministic turn orchestration"]
    A --> ST[("state.py · case binding and replay")]
    A --> L["conversation.py and replies.py · language and local wording"]
    A --> P["privacy.py · fixed issue projection"]
    P --> M["model.py · default mock and strict schema"]
    P -. "separately approved scoped run" .-> LM["live_triage.py · Luna V2"]
    LM --> B[("budget.py · receipt and persistent reservations")]
    LM -. "sanitised issue only" .-> API["OpenAI Responses · Standard, store false"]
    A --> VG["verification.py, investigation.py, gateway.py"]
    VG -->|"case token · verified masked reads"| T["tools.py · simulator interface"]
    A --> R["risk.py · A2 score on customer-confirmed payment"]
    R --> PE["policy_engine.py · v1.0 decision"]
    PE --> G["governance.py · Shadow stages and stop"]
    PE -. "fixture-only hold lifecycle" .-> E["execution.py · immutable proposals and reservations"]
    A -->|"persisted safe escalation"| H["Simulator staff queue"]
    VG -->|"propose_action A-04 · reviewer approves"| H
    A --> AU[("audit.py · global hash chain")]
    VG --> AU
    G --> AU
    AU --> V["verify_chain.py · standalone verification"]
    AU -. "separate custody pending" .-> OP["Operator · audit_checkpoint.py"]
```

| User | Code path and authority |
|---|---|
| Customer | Authenticated simulator ingress, case-bound OTP and two answers, reviewed templates. Handover remains available when evidence or service fails |
| Reviewer | Receives masked case evidence through supported handovers. Authenticated named approval tied to a live immutable proposal is pending |
| Fraud analyst / authorised manager | Role matrix in policy and fixture controls. The simulator's documented kill route stops all stages. Shared simulator credentials are not named operator authority |
| Compliance and audit | Read-only audit views and replay. A separate operator can seal an export after custody is approved and established |
| Operations manager | Uses simulator dashboard, stage endpoint, queue observations and usage estimates |

The model has no direct gateway, execution, stage or case-secret access. A verified masked snapshot is distinct from authoritative evidence about a specific incident. The runtime never enables remote financial dispatch through the fixture lifecycle. Customer-facing responses come from reviewed local wording. [Published interface](../interfaces.md)
