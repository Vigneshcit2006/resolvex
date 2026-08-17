"""Unit tests for the MCP tool layer (mcp_server/tools.py)."""
from mcp_server import tools


def test_check_employee(db_session):
    result = tools.check_employee(db_session, "EMP001")
    assert result["status"] == "ok"
    assert result["name"] == "Arun Kumar"


def test_check_employee_not_found(db_session):
    result = tools.check_employee(db_session, "EMP999")
    assert result["status"] == "not_found"


def test_check_vpn_expired(db_session):
    result = tools.check_vpn(db_session, "EMP001")
    assert result["status"] == "ok"
    assert result["vpn_status"] == "expired"


def test_reset_vpn(db_session):
    result = tools.reset_vpn(db_session, "EMP001")
    assert result["status"] == "ok"
    assert result["new_status"] == "active"


def test_verify_vpn_after_reset(db_session):
    tools.reset_vpn(db_session, "EMP001")
    result = tools.verify_vpn(db_session, "EMP001")
    assert result["verified"] is True


def test_verify_vpn_without_reset_fails(db_session):
    result = tools.verify_vpn(db_session, "EMP001")
    assert result["verified"] is False


def test_check_application_access_missing(db_session):
    result = tools.check_application_access(db_session, "EMP001", "payroll")
    assert result["access"] is False


def test_grant_and_verify_application_access(db_session):
    grant = tools.grant_application_access(db_session, "EMP001", "payroll")
    assert grant["status"] == "ok"
    verify = tools.verify_application_access(db_session, "EMP001", "payroll")
    assert verify["verified"] is True


def test_search_policy_finds_payroll_policy(db_session):
    result = tools.search_policy(db_session, "payroll access finance analyst")
    assert result["matches"]
    assert "Payroll" in result["matches"][0]["title"]


def test_create_and_get_ticket(db_session):
    created = tools.create_ticket(db_session, "EMP001", "VPN issue", "VPN not working", "medium")
    ticket_id = created["ticket_id"]
    fetched = tools.get_ticket(db_session, ticket_id)
    assert fetched["status"] == "ok"
    assert fetched["title"] == "VPN issue"


def test_update_ticket_status(db_session):
    created = tools.create_ticket(db_session, "EMP001", "VPN issue", "VPN not working", "medium")
    updated = tools.update_ticket(db_session, created["ticket_id"], "resolved")
    assert updated["ticket_status"] == "resolved"


def test_create_and_approve_approval_request(db_session):
    created = tools.create_approval_request(
        db_session, "EMP001", "grant_application_access", "Finance analyst requires payroll access", "HIGH",
    )
    approval_id = created["approval_id"]
    approved = tools.approve_request(db_session, approval_id)
    assert approved["approval_status"] == "approved"


def test_reject_approval_request(db_session):
    created = tools.create_approval_request(
        db_session, "EMP001", "grant_application_access", "Finance analyst requires payroll access", "HIGH",
    )
    approval_id = created["approval_id"]
    rejected = tools.reject_request(db_session, approval_id)
    assert rejected["approval_status"] == "rejected"


def test_cannot_approve_twice(db_session):
    created = tools.create_approval_request(
        db_session, "EMP001", "grant_application_access", "reason", "HIGH",
    )
    approval_id = created["approval_id"]
    tools.approve_request(db_session, approval_id)
    second = tools.approve_request(db_session, approval_id)
    assert second["status"] == "error"
