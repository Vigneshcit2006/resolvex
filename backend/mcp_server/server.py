"""Standalone MCP server exposing ResolveX enterprise tools.

Run with:
    python -m mcp_server.server

Any MCP-compatible client (Claude Desktop, an MCP inspector, etc.) can attach
to this server over stdio and call the same enterprise tools that the
ResolveX agents use in-process (see mcp_server/tools.py, the shared
implementation). This satisfies the requirement that agents interact with
enterprise functionality through a real tool layer rather than the database
directly, while still allowing the FastAPI backend to call tools synchronously
without the overhead of a subprocess round-trip for every agent step.
"""
from typing import Any

from mcp.server.fastmcp import FastMCP

from app.database import SessionLocal, init_db
from mcp_server import tools as t

mcp = FastMCP("resolvex-enterprise-tools")


def _session():
    return SessionLocal()


@mcp.tool()
def check_employee(employee_id: str) -> dict[str, Any]:
    """Look up an employee's profile by employee_id."""
    db = _session()
    try:
        return t.check_employee(db, employee_id)
    finally:
        db.close()


@mcp.tool()
def check_vpn(employee_id: str) -> dict[str, Any]:
    """Check an employee's current VPN connection status."""
    db = _session()
    try:
        return t.check_vpn(db, employee_id)
    finally:
        db.close()


@mcp.tool()
def reset_vpn(employee_id: str) -> dict[str, Any]:
    """Reset/re-provision an employee's VPN credentials (MEDIUM risk, auto-executable)."""
    db = _session()
    try:
        return t.reset_vpn(db, employee_id)
    finally:
        db.close()


@mcp.tool()
def verify_vpn(employee_id: str) -> dict[str, Any]:
    """Verify that an employee's VPN is actually active after a reset."""
    db = _session()
    try:
        return t.verify_vpn(db, employee_id)
    finally:
        db.close()


@mcp.tool()
def check_application_access(employee_id: str, application: str) -> dict[str, Any]:
    """Check whether an employee has access to a named application."""
    db = _session()
    try:
        return t.check_application_access(db, employee_id, application)
    finally:
        db.close()


@mcp.tool()
def grant_application_access(employee_id: str, application: str) -> dict[str, Any]:
    """Grant an employee access to a named application (HIGH risk, requires approval)."""
    db = _session()
    try:
        return t.grant_application_access(db, employee_id, application)
    finally:
        db.close()


@mcp.tool()
def verify_application_access(employee_id: str, application: str) -> dict[str, Any]:
    """Verify that application access was actually granted."""
    db = _session()
    try:
        return t.verify_application_access(db, employee_id, application)
    finally:
        db.close()


@mcp.tool()
def search_policy(query: str) -> dict[str, Any]:
    """Search enterprise policy documents for relevant guidance."""
    db = _session()
    try:
        return t.search_policy(db, query)
    finally:
        db.close()


@mcp.tool()
def create_ticket(employee_id: str, title: str, description: str, priority: str = "medium") -> dict[str, Any]:
    """Create a support/escalation ticket."""
    db = _session()
    try:
        return t.create_ticket(db, employee_id, title, description, priority)
    finally:
        db.close()


@mcp.tool()
def get_ticket(ticket_id: int) -> dict[str, Any]:
    """Fetch a ticket by id."""
    db = _session()
    try:
        return t.get_ticket(db, ticket_id)
    finally:
        db.close()


@mcp.tool()
def update_ticket(ticket_id: int, status: str) -> dict[str, Any]:
    """Update a ticket's status."""
    db = _session()
    try:
        return t.update_ticket(db, ticket_id, status)
    finally:
        db.close()


@mcp.tool()
def create_approval_request(employee_id: str, action: str, reason: str, risk_level: str = "") -> dict[str, Any]:
    """Create a human-approval request for a HIGH/CRITICAL risk action."""
    db = _session()
    try:
        return t.create_approval_request(db, employee_id, action, reason, risk_level or None)
    finally:
        db.close()


@mcp.tool()
def get_approval_request(request_id: int) -> dict[str, Any]:
    """Fetch an approval request by id."""
    db = _session()
    try:
        return t.get_approval_request(db, request_id)
    finally:
        db.close()


@mcp.tool()
def approve_request(request_id: int) -> dict[str, Any]:
    """Approve a pending human-approval request."""
    db = _session()
    try:
        return t.approve_request(db, request_id)
    finally:
        db.close()


@mcp.tool()
def reject_request(request_id: int) -> dict[str, Any]:
    """Reject a pending human-approval request."""
    db = _session()
    try:
        return t.reject_request(db, request_id)
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
    mcp.run()
