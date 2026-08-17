"""Access Agent — handles application permissions, payroll access, roles.

Workflow: check_employee -> check_application_access -> search_policy ->
determine risk -> either perform the safe action automatically OR create a
human approval request. HIGH/CRITICAL risk actions are never auto-executed.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from app.agents.verification_agent import VerificationAgent
from app.safety.risk_engine import RiskLevel, get_risk_level, requires_approval
from app.services.tool_client import ToolClient

AGENT_NAME = "access_agent"

# Applications considered administrator/privileged — always CRITICAL, never auto.
_ADMIN_APPLICATIONS = {"admin_console", "administrator", "domain_admin"}


@dataclass
class AccessAgentResult:
    issue: str
    agent: str
    status: str  # resolved | pending_approval | escalated | failed
    detail: str
    verified: bool = False
    approval_id: int | None = None
    evidence: dict[str, Any] = field(default_factory=dict)


class AccessAgent:
    def __init__(self, tools: ToolClient, request_id: str):
        self.tools = tools
        self.request_id = request_id
        self.verifier = VerificationAgent(tools, request_id)

    def _log(self, message: str, status: str = "info", event_type: str = "access_agent"):
        self.tools.log_event(self.request_id, AGENT_NAME, event_type, message, status)

    def handle_access_issue(self, employee_id: str, application: str) -> AccessAgentResult:
        self._log(f"Access Agent activated for '{application}' access investigation.", "info", "activation")

        employee = self.tools.check_employee(employee_id)
        if employee.get("status") != "ok":
            self._log("Employee record not found — cannot verify access eligibility.", "error")
            return AccessAgentResult(issue=application, agent=AGENT_NAME, status="escalated", detail="Employee not found.")

        self._log(f"Checking current {application} access for {employee_id}...", "info")
        access = self.tools.check_application_access(employee_id, application)
        if access.get("access"):
            self._log(f"{application.title()} access already granted — no action needed.", "success")
            return AccessAgentResult(issue=application, agent=AGENT_NAME, status="resolved", detail="Access already granted.", verified=True)

        self._log(f"{application.title()} access is currently missing.", "warning", "diagnosis")

        self._log(f"Retrieving policy guidance for {application} access...", "info")
        policy_result = self.tools.search_policy(f"{application} access {employee['role']} {employee['department']}")
        matches = policy_result.get("matches", [])
        evidence = matches[0] if matches else {}
        if evidence:
            self._log(f"Policy retrieved: \"{evidence['title']}\"", "success", "knowledge")
        else:
            self._log("No specific policy found — defaulting to standard risk classification.", "warning")

        is_admin_request = application.lower() in _ADMIN_APPLICATIONS
        action = "grant_administrator_access" if is_admin_request else "grant_application_access"
        risk = get_risk_level(action)

        self._log(f"Action '{action}' classified as {risk.value} risk.", "warning" if risk != RiskLevel.LOW else "info", "risk_assessment")

        if not requires_approval(action):
            self._log(f"Granting {application} access automatically (risk={risk.value}).", "info", "action")
            grant = self.tools.grant_application_access(employee_id, application)
            if grant.get("status") != "ok":
                return AccessAgentResult(issue=application, agent=AGENT_NAME, status="failed", detail="Grant failed.")
            verified = self.verifier.verify_application_access(employee_id, application)
            status = "resolved" if verified else "failed"
            return AccessAgentResult(
                issue=application, agent=AGENT_NAME, status=status,
                detail=f"{application.title()} access granted automatically.", verified=verified, evidence=evidence,
            )

        reason = (
            f"{employee['role']} in {employee['department']} requesting {application} access. "
            + (f"Policy: {evidence['content']}" if evidence else "No specific policy on file — defaulting to HIGH risk.")
        )
        self._log("Human approval required before granting access.", "warning", "approval_required")
        approval = self.tools.create_approval_request(
            employee_id=employee_id,
            action=action,
            reason=reason,
            risk_level=risk.value,
            request_id=self.request_id,
            payload={"application": application},
        )
        approval_id = approval.get("approval_id")
        self._log(f"Approval request #{approval_id} created ({risk.value} risk).", "warning", "approval_created")
        return AccessAgentResult(
            issue=application, agent=AGENT_NAME, status="pending_approval",
            detail=f"Approval request #{approval_id} awaiting human decision.",
            approval_id=approval_id, evidence=evidence,
        )
