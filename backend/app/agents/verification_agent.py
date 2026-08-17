"""Verification Agent.

Mandatory closing step for every action an agent performs. No agent may
report an issue as resolved without the Verification Agent independently
confirming the underlying state actually changed. This is what separates
ResolveX from a chatbot that merely claims success.
"""
from __future__ import annotations

from app.services.tool_client import ToolClient

AGENT_NAME = "verification_agent"


class VerificationAgent:
    def __init__(self, tools: ToolClient, request_id: str):
        self.tools = tools
        self.request_id = request_id

    def _log(self, message: str, status: str = "info", event_type: str = "verification"):
        self.tools.log_event(self.request_id, AGENT_NAME, event_type, message, status)

    def verify_vpn(self, employee_id: str) -> bool:
        self._log(f"Verifying VPN status for {employee_id}...", "info")
        result = self.tools.verify_vpn(employee_id)
        verified = bool(result.get("verified"))
        if verified:
            self._log("VPN verification successful — connection is active.", "success")
        else:
            self._log("VPN verification FAILED — connection still not active.", "error")
        return verified

    def verify_application_access(self, employee_id: str, application: str) -> bool:
        self._log(f"Verifying {application} access for {employee_id}...", "info")
        result = self.tools.verify_application_access(employee_id, application)
        verified = bool(result.get("verified"))
        if verified:
            self._log(f"{application.title()} access verification successful.", "success")
        else:
            self._log(f"{application.title()} access verification FAILED.", "error")
        return verified

    def verify_ticket_exists(self, ticket_id: int) -> bool:
        self._log(f"Verifying ticket #{ticket_id} exists...", "info")
        result = self.tools.get_ticket(ticket_id)
        verified = result.get("status") == "ok"
        self._log(
            f"Ticket #{ticket_id} verified." if verified else f"Ticket #{ticket_id} could not be verified.",
            "success" if verified else "error",
        )
        return verified
