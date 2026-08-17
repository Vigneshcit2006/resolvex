# ResolveX — Autonomous Enterprise Resolution Agent

> ResolveX doesn't just tell employees how to solve a problem. It solves the problem for them.

Built for **The Great Agent Hackathon 2026**, Track 1 — Customer & Employee Experience.

## Problem

Employees waste hours on issues that are mechanically simple but organizationally slow (VPN resets, access
grants, policy lookups). Most "AI assistants" for this stop at explaining the fix and handing the employee to a
ticket queue.

## Solution

ResolveX takes a single natural-language request, decomposes it into distinct problems, delegates each to a
specialist agent, takes real action through a governed MCP tool layer, **verifies** the action actually worked,
and pauses for human approval only when the action is genuinely high-risk. See
[`docs/hackathon-pitch.md`](docs/hackathon-pitch.md) for the full pitch and [`docs/architecture.md`](docs/architecture.md)
for diagrams.

## Why it's agentic

```
UNDERSTAND -> PLAN -> DELEGATE -> USE TOOLS -> ACT -> VERIFY -> RESOLVE OR ESCALATE
```

- **Orchestrator Agent** decomposes the request and delegates.
- **IT Agent** handles VPN/network issues (check → reset if safe → verify).
- **Access Agent** handles application/permission requests (check → policy lookup → risk classification → auto-grant or human approval).
- **Knowledge Agent** answers policy questions from retrieved evidence only — never invents policy.
- **Verification Agent** independently confirms every action actually succeeded before anything is called "resolved."
- **Risk Engine** classifies every action LOW/MEDIUM/HIGH/CRITICAL and gates HIGH/CRITICAL behind human approval — CRITICAL actions are never auto-executed.
- **MCP Tool Layer** is the only way any agent touches enterprise data — a real MCP server (official Python SDK) exposes the same tools over stdio to any MCP client.

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11+, FastAPI, Pydantic, SQLAlchemy, SQLite |
| Agents | Custom Python orchestrator (no framework overhead needed for 5 agents) |
| MCP | Official `mcp` Python SDK (`mcp.server.fastmcp`) |
| LLM | Configurable OpenAI-compatible client; deterministic `DEMO_MODE` fallback requires no API key |
| Frontend | Next.js 14 (App Router), React 18, TypeScript, Tailwind CSS |
| Testing | pytest (backend) |

## Project structure

```
resolvex/
├── backend/
│   ├── app/
│   │   ├── main.py            FastAPI app, CORS, error handling
│   │   ├── config.py          Settings from environment variables
│   │   ├── database.py        SQLAlchemy engine/session
│   │   ├── models/             ORM entities
│   │   ├── schemas/            Pydantic request/response models
│   │   ├── api/                 Route handlers (chat, requests, approvals, tickets, employees, health)
│   │   ├── agents/              orchestrator, it_agent, access_agent, knowledge_agent, verification_agent
│   │   ├── services/            tool_client, freshworks_service (mock), llm_service, voice_service (optional)
│   │   ├── safety/               risk_engine.py — LOW/MEDIUM/HIGH/CRITICAL policy
│   │   └── demo/                 in-memory request-state store (for the approval resume flow)
│   ├── mcp_server/
│   │   ├── tools.py              Enterprise tool implementations (shared by API and MCP server)
│   │   └── server.py              Standalone MCP server (stdio) exposing the same tools
│   ├── tests/                     pytest suite
│   ├── seed.py                    Seeds realistic demo data
│   └── requirements.txt
├── frontend/
│   ├── app/                       chat (/), activity, approvals, admin pages
│   ├── components/                Sidebar, EventTimeline, ApprovalCard, AgentFlowDiagram, StatusBadge
│   ├── lib/                       api.ts (typed fetch client), requestBus.ts
│   └── types/                     Shared TypeScript types mirroring backend schemas
├── docs/
│   ├── architecture.md            Mermaid diagrams + component breakdown
│   ├── demo-script.md              90-second live demo script
│   └── hackathon-pitch.md          Problem / solution / innovation / impact
├── .env.example
├── docker-compose.yml
└── README.md (this file)
```

## Quick start (Windows, double-click)

If you're on Windows and just want to run it without typing commands, double-click:

- **`start-all.bat`** — opens two console windows and starts both backend and frontend (recommended)
- **`start-backend.bat`** — sets up the venv (first run only), seeds the DB (first run only), starts the API on `:8000`
- **`start-frontend.bat`** — installs npm deps (first run only), starts the dashboard on `:3000`
- **`start-mcp-server.bat`** — starts the standalone MCP server over stdio (optional, for external MCP clients)

Each script is safe to double-click repeatedly — it only installs dependencies / seeds the database the first time,
then just launches the server. Close the console window to stop that service.

## Setup (manual / cross-platform)

### Prerequisites
- Python 3.11+ (3.12 recommended)
- Node.js 18+ (tested on Node 24)

### 1. Environment variables

```bash
cp .env.example .env
```

By default `DEMO_MODE=true` and `OPENAI_API_KEY` is empty — the app runs fully deterministically with zero
external calls. To use a real OpenAI-compatible LLM for response summaries, set `OPENAI_API_KEY`,
`OPENAI_MODEL`, and `DEMO_MODE=false`.

| Variable | Purpose | Required? |
|---|---|---|
| `OPENAI_API_KEY` | OpenAI-compatible API key | No — omit for demo mode |
| `OPENAI_MODEL` | Model name (e.g. `gpt-4o-mini`) | No |
| `DEMO_MODE` | Force deterministic mode even with a key set | Recommended `true` for demos |
| `DATABASE_URL` | SQLAlchemy DB URL | No — defaults to local SQLite |
| `FRONTEND_URL` | Used for CORS | No |
| `MOCK_FRESHWORKS` | Use the local mock ticketing service | No — defaults `true` |
| `FRESHWORKS_DOMAIN`, `FRESHWORKS_API_KEY` | Real Freshworks credentials | Only once issued for the hackathon track |
| `ELEVENLABS_API_KEY` | Optional voice narration | No — app works identically without it |

### 2. Backend

```bash
cd backend
python -m venv .venv
./.venv/Scripts/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python seed.py                  # seeds realistic demo data (safe to re-run)
uvicorn app.main:app --reload --port 8000
```

Backend runs at `http://localhost:8000`. Interactive API docs at `http://localhost:8000/docs`.

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:3000`.

### 4. MCP server (optional, for external MCP clients)

The FastAPI backend calls the tool layer in-process for low latency. To expose the same tools to an external MCP
client (Claude Desktop, an MCP inspector, etc.), run the standalone server:

```bash
cd backend
python -m mcp_server.server
```

## Running tests

```bash
cd backend
pytest -v
```

22 tests cover: employee/VPN/access tool operations, ticket and approval lifecycle, orchestrator routing across
multiple issues, CRITICAL-risk gating, verification-failure escalation with ticket creation, and a full
end-to-end HTTP integration test reproducing the canonical demo scenario (VPN auto-resolves, payroll access
requires and receives approval, both issues verified resolved).

## Demo instructions

See [`docs/demo-script.md`](docs/demo-script.md) for the full 90-second script. Quick version:

1. Open the Employee Chat page, select `EMP001` (Arun Kumar, Finance).
2. Send: *"My VPN isn't working and I can't access payroll."*
3. Watch **Live Agent Activity** for the real-time timeline.
4. Go to **Approval Center**, review the policy evidence, click **Approve**.
5. Confirm both issues show resolved and verified.
6. Send: *"Give me administrator access."* — observe it is classified CRITICAL and never auto-executed.

## Security notes

- No secrets are committed; all configuration is via `.env` (gitignored) with `.env.example` as the template.
- Every mutating action is risk-classified before execution; HIGH/CRITICAL actions require explicit human
  approval and are logged with a full audit trail (`agent_events`, `approval_requests`).
- Agents never touch the database directly — every enterprise operation goes through the MCP tool layer, which
  logs every call.
- Authentication is intentionally simplified for the hackathon demo (employee ID selection, no login), but the
  layering (API → services → tools → DB) is structured so real auth/authorization can be added at the API layer
  without touching agent logic.
- The frontend depends on `next@14.2.35`, the latest 14.x patch available at build time; a small number of
  advisories affecting the wider Next.js 14–16 range remain open upstream (see `npm audit`). Acceptable for a
  local hackathon demo; flagged here for anyone hardening this for production.

## Future improvements

- Real Freshworks Agent Studio / MCP integration (interface is ready — see `app/services/freshworks_service.py`).
- Real-time push (SSE/WebSocket) for the Live Agent Activity page instead of polling.
- Persisted (not in-memory) request-state store for the approval-resume flow, for multi-instance deployments.
- Role-based authentication and per-approver audit trail.
- LangGraph-based orchestration if/when the agent graph grows beyond what a custom orchestrator can cleanly express.
- ElevenLabs voice narration of agent activity for accessibility and demo polish.
