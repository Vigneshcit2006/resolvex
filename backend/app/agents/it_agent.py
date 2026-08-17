"""IT Agent — handles VPN, network, and basic IT support issues.

Workflow: check_vpn -> diagnose -> reset_vpn (if safe/MEDIUM risk) -> verify_vpn.
Only reports success once the Verification Agent independently confirms it.
"""
from __future__ import annotations

from dataclasses import dataclass

from app.agents.verification_agent import VerificationAgent
from app.safety.risk_engine import RiskLevel, get_risk_level
from app.services.tool_client import ToolClient

AGENT_NAME = "it_agent"


@dataclass
class ITAgentResult:
    issue: str
    agent: str
    status: str  # resolved | failed | escalated
    detail: str
    verified: bool


class ITAgent:
    def __init__(self, tools: ToolClient, request_id: str):
        self.tools = tools
        self.request_id = request_id
        self.verifier = VerificationAgent(tools, request_id)

    def _log(self, message: str, status: str = "info", event_type: str = "it_agent"):
        self.tools.log_event(self.request_id, AGENT_NAME, event_type, message, status)

    def handle_vpn_issue(self, employee_id: str) -> ITAgentResult:
        self._log("IT Agent activated for VPN investigation.", "info", "activation")
        self._log(f"Checking VPN status for {employee_id}...", "info")
        vpn = self.tools.check_vpn(employee_id)

        if vpn.get("status") != "ok":
            self._log("Could not retrieve VPN status — employee or VPN record not found.", "error")
            return ITAgentResult(
                issue="vpn", agent=AGENT_NAME, status="escalated",
                detail="VPN record not found for this employee.", verified=False,
            )

        vpn_status = vpn["vpn_status"]
        if vpn_status == "active" and vpn.get("enabled"):
            self._log("VPN is already active — no action needed.", "success")
            return ITAgentResult(issue="vpn", agent=AGENT_NAME, status="resolved", detail="VPN already active.", verified=True)

        self._log(f"VPN issue identified: status is '{vpn_status}'.", "warning", "diagnosis")

        risk = get_risk_level("reset_vpn")
        if risk not in (RiskLevel.LOW, RiskLevel.MEDIUM):
            self._log("VPN reset classified above auto-execution threshold — escalating.", "warning")
            return ITAgentResult(issue="vpn", agent=AGENT_NAME, status="escalated", detail="Reset requires approval.", verified=False)

        self._log("Resetting VPN (MEDIUM risk — auto-executable, logged).", "info", "action")
        reset_result = self.tools.reset_vpn(employee_id)
        if reset_result.get("status") != "ok":
            self._log("VPN reset failed.", "error")
            return ITAgentResult(issue="vpn", agent=AGENT_NAME, status="failed", detail="Reset operation failed.", verified=False)

        verified = self.verifier.verify_vpn(employee_id)
        if verified:
            return ITAgentResult(issue="vpn", agent=AGENT_NAME, status="resolved", detail="VPN reset and verified active.", verified=True)

        self._log("Verification failed after reset — escalating to human IT support.", "error")
        return ITAgentResult(issue="vpn", agent=AGENT_NAME, status="failed", detail="VPN reset did not verify successfully.", verified=False)
