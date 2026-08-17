"""Thin façade agents use to reach enterprise tools.

Agents must never touch SQLAlchemy models directly. Every enterprise
operation goes through this client, which delegates to the shared MCP tool
implementations in mcp_server/tools.py -- the exact same functions a real
MCP client (Claude Desktop, an MCP inspector) would invoke when talking to
mcp_server/server.py over stdio.
"""
from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from mcp_server import tools as _tools


class ToolClient:
    def __init__(self, db: Session):
        self._db = db

    def check_employee(self, employee_id: str) -> dict[str, Any]:
        return _tools.check_employee(self._db, employee_id)

    def check_vpn(self, employee_id: str) -> dict[str, Any]:
        return _tools.check_vpn(self._db, employee_id)

    def reset_vpn(self, employee_id: str) -> dict[str, Any]:
        return _tools.reset_vpn(self._db, employee_id)

    def verify_vpn(self, employee_id: str) -> dict[str, Any]:
        return _tools.verify_vpn(self._db, employee_id)

    def check_application_access(self, employee_id: str, application: str) -> dict[str, Any]:
        return _tools.check_application_access(self._db, employee_id, application)

    def grant_application_access(self, employee_id: str, application: str) -> dict[str, Any]:
        return _tools.grant_application_access(self._db, employee_id, application)

    def verify_application_access(self, employee_id: str, application: str) -> dict[str, Any]:
        return _tools.verify_application_access(self._db, employee_id, application)

    def search_policy(self, query: str) -> dict[str, Any]:
        return _tools.search_policy(self._db, query)

    def create_ticket(self, employee_id: str, title: str, description: str, priority: str = "medium") -> dict[str, Any]:
        return _tools.create_ticket(self._db, employee_id, title, description, priority)

    def get_ticket(self, ticket_id: int) -> dict[str, Any]:
        return _tools.get_ticket(self._db, ticket_id)

    def update_ticket(self, ticket_id: int, status: str) -> dict[str, Any]:
        return _tools.update_ticket(self._db, ticket_id, status)

    def create_approval_request(
        self,
        employee_id: str,
        action: str,
        reason: str,
        risk_level: str | None = None,
        request_id: str = "",
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        return _tools.create_approval_request(self._db, employee_id, action, reason, risk_level, request_id, payload)

    def get_approval_request(self, request_id: int) -> dict[str, Any]:
        return _tools.get_approval_request(self._db, request_id)

    def approve_request(self, request_id: int) -> dict[str, Any]:
        return _tools.approve_request(self._db, request_id)

    def reject_request(self, request_id: int) -> dict[str, Any]:
        return _tools.reject_request(self._db, request_id)

    def log_event(self, request_id: str, agent: str, event_type: str, message: str, status: str = "info"):
        return _tools.log_agent_event(self._db, request_id, agent, event_type, message, status)
