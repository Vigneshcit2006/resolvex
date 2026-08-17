# ResolveX — Hackathon Pitch

**The Great Agent Hackathon 2026 — Track 1: Customer & Employee Experience**

> ResolveX doesn't just tell employees how to solve a problem. It solves the problem for them.

## Problem

Enterprise employees lose hours a week on issues that are mechanically simple but organizationally slow: a VPN
that needs resetting, an access grant that needs a policy check and a sign-off, a policy question that requires
digging through a wiki. Existing "AI assistants" in this space are chatbots — they explain the runbook, then
hand the employee back to a ticket queue. The employee still has to wait, or go do the multi-step fix themselves.

## Solution

ResolveX is an autonomous multi-agent system that takes a single natural-language request, decomposes it into
distinct problems, and **actually resolves them** — safely. It checks state, takes real action through a governed
tool layer, verifies the action worked, and only stops for a human when the action is genuinely high-risk.

Input: *"My VPN isn't working and I can't access payroll."*
Output: VPN reset and verified automatically; payroll access routed to a one-click human approval with the exact
policy evidence attached, then granted and verified the moment it's approved. Two problems, one interaction,
full auditability.

## Why it's agentic (not a chatbot with extra steps)

- **Decomposition & delegation**: one orchestrator, five specialist agents (IT, Access, Knowledge, Verification,
  plus the orchestrator itself), each with a narrow, auditable responsibility.
- **Real tool use via MCP**: every enterprise action — check VPN, reset VPN, grant access, search policy, create
  a ticket — is a discrete MCP tool call, logged and replayable, not inline database writes.
- **Risk-aware autonomy**: a four-tier risk engine (LOW/MEDIUM/HIGH/CRITICAL) decides, per action, what may run
  automatically and what must pause for a human — and CRITICAL actions (like granting admin rights) are
  architecturally incapable of running without a human decision.
- **Verification as a mandatory step**: a dedicated Verification Agent independently re-checks system state after
  every mutating action. The system never reports "resolved" on an assumption.
- **Escalation as a designed outcome**: when verification fails or a policy has no answer, the system creates a
  ticket with full context instead of failing silently.

## Technical execution

- FastAPI + SQLAlchemy + SQLite backend with a clean agent/service/safety layering.
- A real MCP server (`mcp_server/server.py`, official Python MCP SDK) exposing every enterprise tool over stdio,
  so any MCP client — not just this app — can drive the same governed operations.
- Configurable LLM layer (OpenAI-compatible) used only for the human-readable summary; all planning and safety
  decisions are deterministic, so the demo is 100% reliable with zero external dependencies (`DEMO_MODE=true`).
- A Freshworks service abstraction ready for the track's ticketing integration, backed today by a clearly-labeled
  mock so the app runs without hackathon credentials.
- Next.js + TypeScript + Tailwind dashboard with four purpose-built views: employee chat, a live multi-agent
  activity timeline, a human approval center, and an admin/system view — because a multi-agent system that hides
  its own reasoning is a wasted opportunity in a live demo.

## Impact

- **Time saved**: routine IT/access issues resolved in seconds instead of a ticket-queue wait measured in hours
  or days.
- **Governance, not just speed**: every action is risk-classified, every high-risk action is human-gated, every
  action is verified and audit-logged — this is a system an enterprise security team could actually approve.
- **Extensible pattern**: the same orchestrator → specialist → tool → verify loop generalizes far beyond VPN and
  payroll — HR onboarding, software licensing, facilities requests, and more, without changing the core
  architecture.
