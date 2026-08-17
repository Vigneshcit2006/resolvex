"""Tests for orchestrator routing, risk gating, and verification-failure handling."""
from unittest.mock import patch

from app.agents.orchestrator import Orchestrator
from app.services.tool_client import ToolClient


def test_orchestrator_routes_vpn_and_payroll_issue(db_session):
    tools = ToolClient(db_session)
    orchestrator = Orchestrator(tools, "req-test-1")
    outcome = orchestrator.handle("EMP001", "My VPN isn't working and I can't access payroll.")

    agents_used = {step.agent for step in outcome.plan}
    assert "it_agent" in agents_used
    assert "access_agent" in agents_used

    vpn_result = next(r for r in outcome.results if r.issue == "vpn")
    assert vpn_result.status == "resolved"
    assert vpn_result.verified is True

    payroll_result = next(r for r in outcome.results if r.issue == "payroll")
    assert payroll_result.status == "pending_approval"
    assert payroll_result.approval_id is not None

    assert outcome.status == "pending_approval"


def test_orchestrator_admin_request_requires_critical_approval(db_session):
    tools = ToolClient(db_session)
    orchestrator = Orchestrator(tools, "req-test-2")
    outcome = orchestrator.handle("EMP001", "Give me administrator access.")

    admin_result = next(r for r in outcome.results if r.agent == "access_agent")
    assert admin_result.status == "pending_approval"
    assert outcome.status == "pending_approval"

    from app.models import ApprovalRequest
    approval = db_session.query(ApprovalRequest).filter(ApprovalRequest.id == admin_result.approval_id).first()
    assert approval.risk_level == "CRITICAL"


def test_orchestrator_unknown_employee_escalates(db_session):
    tools = ToolClient(db_session)
    orchestrator = Orchestrator(tools, "req-test-3")
    outcome = orchestrator.handle("EMP999", "My VPN isn't working.")
    assert outcome.status == "escalated"


def test_verification_failure_escalates_with_ticket(db_session):
    tools = ToolClient(db_session)
    orchestrator = Orchestrator(tools, "req-test-4")

    with patch("mcp_server.tools.verify_vpn", return_value={"status": "ok", "verified": False}):
        outcome = orchestrator.handle("EMP001", "My VPN isn't working.")

    vpn_result = next(r for r in outcome.results if r.issue == "vpn")
    assert vpn_result.status == "failed"
    assert "Escalated as ticket" in vpn_result.detail

    from app.models import Ticket
    tickets = db_session.query(Ticket).filter(Ticket.employee_id == "EMP001").all()
    assert len(tickets) == 1
