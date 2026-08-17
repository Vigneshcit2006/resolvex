"""Orchestrator Agent — the entry point for every employee request.

UNDERSTAND -> PLAN -> DELEGATE -> USE TOOLS -> ACT -> VERIFY -> RESOLVE OR ESCALATE

Issue detection is deterministic/rule-based so the hackathon demo is 100%
reliable without any external dependency (DEMO_MODE). When an OpenAI-compatible
API key is configured, the orchestrator additionally asks the LLM to draft the
natural-language summary shown to the employee -- but the plan, delegation,
and safety decisions always stay deterministic and auditable.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

from app.agents.access_agent import AccessAgent
from app.agents.it_agent import ITAgent
from app.agents.knowledge_agent import KnowledgeAgent
from app.demo.request_store import RequestState, get_request_store
from app.services.llm_service import LLMUnavailableError, get_llm_service
from app.services.tool_client import ToolClient

AGENT_NAME = "orchestrator"

_VPN_KEYWORDS = ("vpn", "network", "connect", "internet", "wifi")
_ADMIN_KEYWORDS = ("administrator", "admin access", "admin rights", "root access", "sudo")
_PAYROLL_KEYWORDS = ("payroll", "salary", "pay slip", "paystub", "compensation")
_POLICY_KEYWORDS = ("policy", "what is the policy", "how does", "am i eligible", "eligible for")

_APPLICATION_KEYWORDS: dict[str, tuple[str, ...]] = {
    "payroll": _PAYROLL_KEYWORDS,
    "hr_system": ("hr system", "hr portal", "leave request", "timesheet"),
    "expense_system": ("expense", "reimbursement"),
    "admin_console": _ADMIN_KEYWORDS,
}


@dataclass
class PlanStep:
    step: int
    agent: str
    issue: str
    status: str = "pending"


@dataclass
class IssueResult:
    issue: str
    agent: str
    status: str
    detail: str
    verified: bool = False
    approval_id: int | None = None


@dataclass
class OrchestrationOutcome:
    request_id: str
    response: str
    status: str
    plan: list[PlanStep]
    results: list[IssueResult]
    metrics: dict[str, Any] = field(default_factory=dict)


def _detect_issues(message: str) -> list[dict[str, str]]:
    """Deterministic natural-language understanding: which specialist issues does this message contain?"""
    lowered = message.lower()
    issues: list[dict[str, str]] = []

    if any(kw in lowered for kw in _VPN_KEYWORDS):
        issues.append({"type": "vpn", "agent": "it_agent"})

    for app_name, keywords in _APPLICATION_KEYWORDS.items():
        if any(kw in lowered for kw in keywords):
            issues.append({"type": app_name, "agent": "access_agent"})

    if not issues or any(kw in lowered for kw in _POLICY_KEYWORDS):
        # No actionable issue detected, or the employee is explicitly asking a policy question.
        if not any(i["agent"] == "access_agent" for i in issues) and not any(i["agent"] == "it_agent" for i in issues):
            issues.append({"type": "policy_question", "agent": "knowledge_agent"})

    return issues


def compute_overall_status(results: list[IssueResult]) -> str:
    if not results:
        return "escalated"
    statuses = {r.status for r in results}
    if "pending_approval" in statuses:
        return "pending_approval"
    if statuses == {"resolved"}:
        return "resolved"
    if "resolved" in statuses and statuses.issubset({"resolved", "escalated", "failed"}):
        return "partially_resolved"
    return "escalated"


class Orchestrator:
    def __init__(self, tools: ToolClient, request_id: str):
        self.tools = tools
        self.request_id = request_id

    def _log(self, message: str, status: str = "info", event_type: str = "orchestration"):
        self.tools.log_event(self.request_id, AGENT_NAME, event_type, message, status)

    def handle(self, employee_id: str, message: str) -> OrchestrationOutcome:
        start = time.monotonic()
        self._log("Request received.", "info", "received")

        employee = self.tools.check_employee(employee_id)
        if employee.get("status") != "ok":
            self._log(f"Unknown employee_id '{employee_id}'.", "error")
            return OrchestrationOutcome(
                request_id=self.request_id,
                response=f"I couldn't find an employee record for '{employee_id}'. Please check the ID and try again.",
                status="escalated",
                plan=[],
                results=[],
                metrics={"duration_seconds": round(time.monotonic() - start, 2), "human_interventions": 0, "total_actions": 0},
            )

        self._log("Orchestrator analyzing request...", "info", "analysis")
        issues = _detect_issues(message)

        plan = [
            PlanStep(step=i + 1, agent=issue["agent"], issue=issue["type"])
            for i, issue in enumerate(issues)
        ]
        plan_summary = ", ".join(f"{p.agent} -> {p.issue}" for p in plan)
        self._log(f"Plan created: {plan_summary}", "success", "plan_created")

        results: list[IssueResult] = []
        for step in plan:
            step.status = "in_progress"
            if step.agent == "it_agent" and step.issue == "vpn":
                it_agent = ITAgent(self.tools, self.request_id)
                r = it_agent.handle_vpn_issue(employee_id)
                results.append(IssueResult(issue=r.issue, agent=r.agent, status=r.status, detail=r.detail, verified=r.verified))
            elif step.agent == "access_agent":
                access_agent = AccessAgent(self.tools, self.request_id)
                r = access_agent.handle_access_issue(employee_id, step.issue)
                results.append(
                    IssueResult(
                        issue=r.issue, agent=r.agent, status=r.status, detail=r.detail,
                        verified=r.verified, approval_id=r.approval_id,
                    )
                )
                if r.approval_id:
                    get_request_store().link_approval(r.approval_id, self.request_id, r.issue)
            elif step.agent == "knowledge_agent":
                knowledge_agent = KnowledgeAgent(self.tools, self.request_id)
                answer = knowledge_agent.answer(message)
                results.append(
                    IssueResult(
                        issue="policy_question", agent="knowledge_agent",
                        status="resolved" if answer.confidence > 0 else "escalated",
                        detail=answer.answer, verified=answer.confidence > 0,
                    )
                )
            step.status = "done"

        # Escalate anything that failed outright (not merely pending approval).
        for r in results:
            if r.status == "failed":
                self._log(f"Issue '{r.issue}' could not be resolved automatically — creating escalation ticket.", "warning", "escalation")
                ticket = self.tools.create_ticket(
                    employee_id=employee_id,
                    title=f"Escalation: {r.issue} could not be auto-resolved",
                    description=r.detail,
                    priority="high",
                )
                r.detail += f" Escalated as ticket #{ticket.get('ticket_id')}."
                for step in plan:
                    if step.issue == r.issue:
                        step.status = "escalated"

        overall_status = self._compute_status(results)
        response_text = self._build_response(employee, results, overall_status)

        human_interventions = sum(1 for r in results if r.status == "pending_approval")
        total_actions = len([e for e in results])
        metrics = {
            "duration_seconds": round(time.monotonic() - start, 2),
            "human_interventions": human_interventions,
            "total_actions": total_actions,
            "issues_detected": len(issues),
        }

        self._log(f"Final status: {overall_status}.", "success" if overall_status == "resolved" else "warning", "completed")

        get_request_store().save(
            RequestState(
                request_id=self.request_id,
                employee_id=employee_id,
                message=message,
                plan=[step.__dict__ for step in plan],
                results=[r.__dict__ for r in results],
                metrics=metrics,
                status=overall_status,
                started_at=start,
            )
        )

        return OrchestrationOutcome(
            request_id=self.request_id, response=response_text, status=overall_status,
            plan=plan, results=results, metrics=metrics,
        )

    @staticmethod
    def _compute_status(results: list[IssueResult]) -> str:
        return compute_overall_status(results)

    def _build_response(self, employee: dict[str, Any], results: list[IssueResult], overall_status: str) -> str:
        llm = get_llm_service()
        if llm.available:
            try:
                summary = llm.complete_json(
                    system_prompt=(
                        "You are ResolveX, an enterprise IT/HR resolution assistant. Summarize the outcome of the "
                        "agent actions for the employee in 2-3 sentences. Be factual, only use the provided results, "
                        "never invent outcomes. Respond as JSON: {\"summary\": \"...\"}"
                    ),
                    user_prompt=f"Employee: {employee['name']}. Results: {[r.__dict__ for r in results]}. Overall status: {overall_status}.",
                )
                if summary.get("summary"):
                    return summary["summary"]
            except LLMUnavailableError:
                pass  # fall through to deterministic summary

        lines = []
        for r in results:
            if r.status == "resolved":
                lines.append(f"✓ {r.issue.replace('_', ' ').title()}: resolved and verified.")
            elif r.status == "pending_approval":
                lines.append(f"⚠ {r.issue.replace('_', ' ').title()}: awaiting human approval before I can proceed.")
            elif r.status == "escalated":
                lines.append(f"⚠ {r.issue.replace('_', ' ').title()}: escalated to a human — {r.detail}")
            else:
                lines.append(f"✗ {r.issue.replace('_', ' ').title()}: {r.detail}")
        return "I'll investigate this now.\n" + "\n".join(lines)
