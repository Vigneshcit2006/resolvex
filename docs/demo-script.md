# ResolveX — 90-Second Demo Script

**Setup (before you go on stage):** backend running on `:8000`, frontend on `:3000`, `DEMO_MODE=true`,
database freshly seeded (`python seed.py`). Open the **Employee Chat** page with employee `EMP001` selected.

---

### 0:00 – 0:10 | The hook
> "Most enterprise AI assistants tell employees how to fix a problem. ResolveX actually fixes it — safely,
> and with a human in the loop when it matters. Watch."

### 0:10 – 0:25 | Send the compound request
Type (or click the quick-prompt button):
> "My VPN isn't working and I can't access payroll."

Point out as the response streams in:
- The Orchestrator identified **two separate issues** in one sentence.
- It built a plan and routed each to a specialist agent.

### 0:25 – 0:45 | Switch to Live Agent Activity
Click **Live Agent Activity** in the sidebar. Narrate the timeline as it (already) shows:
- ✓ IT Agent checked the VPN → found it **expired**
- ✓ IT Agent reset it automatically (MEDIUM risk — safe, logged, no human needed)
- ✓ Verification Agent **independently confirmed** the VPN is active — "we don't just claim success"
- ✓ Access Agent checked payroll access → missing
- ✓ Knowledge Agent retrieved the actual policy — "no invented answers, only retrieved evidence"
- ⚠ Payroll access classified **HIGH risk** → paused for human approval

### 0:45 – 1:05 | Approval Center
Click **Approval Center**. Show the pending card: employee, action, risk badge, and the *evidence* — the real
policy text the Access Agent retrieved. Click **APPROVE**.
> "That's the human-in-the-loop gate. Nothing high-risk ever runs without this."

### 1:05 – 1:20 | Verified resolution
Go back to **Employee Chat** (or refresh). Show:
- Payroll access now shows **resolved**, verification badge green.
- Both issues: VPN ✓, Payroll ✓. One human approval. Total resolution time under a few seconds of agent work.

### 1:20 – 1:30 | The safety punchline
Type a second message:
> "Give me administrator access."

Show it immediately gets classified **CRITICAL** and stops at the Approval Center — it is never auto-executed,
no matter what.
> "That's the whole pitch: autonomous where it's safe, human where it isn't, and always verified before we
> call it done."

---

## Fallback if live demo breaks
Everything above runs 100% deterministically in `DEMO_MODE=true` with zero external dependencies — no network
calls, no flaky LLM output. If anything looks off, re-run `python seed.py` and refresh the browser; the sequence
is fully reproducible every time.
