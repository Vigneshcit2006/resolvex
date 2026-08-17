# ResolveX — Architecture

## System overview

```mermaid
flowchart TD
    Employee[Employee] -->|natural language request| Frontend[Next.js Dashboard]
    Frontend -->|POST /api/chat| API[FastAPI Backend]
    API --> Orchestrator[Orchestrator Agent]

    Orchestrator -->|VPN / network issues| ITAgent[IT Agent]
    Orchestrator -->|access / payroll / permissions| AccessAgent[Access Agent]
    Orchestrator -->|policy questions| KnowledgeAgent[Knowledge Agent]

    ITAgent --> Tools[MCP Tool Layer]
    AccessAgent --> Tools
    KnowledgeAgent --> Tools

    AccessAgent -->|HIGH / CRITICAL risk| RiskEngine[Risk Engine]
    RiskEngine -->|requires approval| ApprovalQueue[Approval Request]
    ApprovalQueue -->|human decision| Frontend

    ITAgent --> Verification[Verification Agent]
    AccessAgent --> Verification
    Verification --> Tools

    Tools --> DB[(SQLite)]
    Tools --> Freshworks[FreshworksService - mock/real]
```

## Agent loop

Every request runs through the same seven-stage loop:

```
UNDERSTAND -> PLAN -> DELEGATE -> USE TOOLS -> ACT -> VERIFY -> RESOLVE OR ESCALATE
```

```mermaid
sequenceDiagram
    participant E as Employee
    participant O as Orchestrator
    participant IT as IT Agent
    participant AC as Access Agent
    participant K as Knowledge Agent
    participant V as Verification Agent
    participant M as MCP Tools
    participant H as Human (Approval Center)

    E->>O: "My VPN isn't working and I can't access payroll."
    O->>O: Detect issues: [vpn, payroll]
    O->>IT: Investigate VPN
    IT->>M: check_vpn
    M-->>IT: status=expired
    IT->>M: reset_vpn (MEDIUM risk, auto)
    IT->>V: verify_vpn
    V->>M: verify_vpn
    M-->>V: verified=true
    V-->>IT: confirmed
    IT-->>O: VPN resolved

    O->>AC: Investigate payroll access
    AC->>M: check_employee, check_application_access
    AC->>K: search_policy(payroll)
    K->>M: search_policy
    M-->>K: policy match
    AC->>AC: classify risk = HIGH
    AC->>M: create_approval_request
    AC-->>O: pending_approval

    H->>M: approve_request
    M-->>H: approved
    AC->>M: grant_application_access
    AC->>V: verify_application_access
    V-->>AC: confirmed
    O-->>E: Both issues resolved (1 human approval)
```

## Component responsibilities

| Component | Responsibility |
|---|---|
| **Orchestrator Agent** | Understands the request, builds a plan, delegates to specialists, aggregates results, decides resolve vs. escalate. Never executes risky actions itself. |
| **IT Agent** | VPN/network troubleshooting: check → diagnose → reset (if safe) → verify. |
| **Access Agent** | Application/permission requests: check employee + access → retrieve policy → classify risk → auto-grant (LOW/MEDIUM) or create an approval request (HIGH/CRITICAL). |
| **Knowledge Agent** | Answers policy questions using only retrieved policy evidence — never invents an answer. |
| **Verification Agent** | Mandatory closing step for every mutating action. Re-checks system state independently; nothing is reported "resolved" without it. |
| **Risk Engine** (`app/safety/risk_engine.py`) | Single source of truth mapping actions → LOW/MEDIUM/HIGH/CRITICAL and whether human approval is required. |
| **MCP Tool Layer** (`mcp_server/tools.py`, `mcp_server/server.py`) | The only way agents touch enterprise data. Also runnable as a standalone MCP server over stdio for any MCP client. |
| **FreshworksService** | Ticketing abstraction. Mock implementation backs local SQLite; a real implementation can be dropped in once Freshworks credentials exist, with zero changes to calling code. |

## Why this is "agentic," not a chatbot

1. **Autonomous multi-step execution** — the system performs real actions (VPN reset, access grants), not just instructions.
2. **Multi-agent delegation** — a single orchestrator decomposes a compound request and routes each piece to a specialist.
3. **Tool use via MCP** — every enterprise action goes through a discrete, auditable tool call, not ad hoc code.
4. **Risk-aware autonomy** — a risk engine decides what can run automatically vs. what must pause for a human.
5. **Verification, not assumption** — a dedicated agent independently re-checks state after every action.
6. **Escalation as a first-class outcome** — failures produce tickets with full context, not silent failure.

## Data model

See `backend/app/models/entities.py` for the SQLAlchemy schema: `employees`, `vpn_status`, `application_access`,
`tickets`, `approval_requests`, `agent_events`, `policies`.

## Configuration & extension points

- **LLM**: `app/services/llm_service.py` — OpenAI-compatible client, used only for the human-readable summary when
  `OPENAI_API_KEY` is set and `DEMO_MODE=false`. All planning/safety logic stays deterministic regardless.
- **Freshworks**: `app/services/freshworks_service.py` — swap `MockFreshworksService` for a real implementation once
  Freshworks Agent Studio / MCP credentials are available for the hackathon track.
- **Voice**: `app/services/voice_service.py` — optional ElevenLabs narration hook, inert unless `ELEVENLABS_API_KEY` is set.
