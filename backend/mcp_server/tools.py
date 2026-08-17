"""Enterprise tool implementations exposed through MCP.

Every function here is a discrete enterprise operation (VPN, access,
tickets, approvals, policy search). Agents never touch the database
directly -- they call these tools, and every call is logged for audit.

Each tool returns a plain JSON-serializable dict so it can be used
identically whether invoked in-process by the orchestrator or remotely
through the MCP protocol server in mcp_server/server.py.
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Callable

from sqlalchemy.orm import Session

from app.models import (
    AgentEvent,
    ApplicationAccess,
    ApprovalRequest,
    Employee,
    Policy,
    Ticket,
    VpnStatus,
)
from app.safety.risk_engine import get_risk_level

TOOL_CALL_LOG: list[dict[str, Any]] = []


def _log_tool_call(tool_name: str, args: dict[str, Any], result: dict[str, Any]) -> None:
    """In-memory audit trail of every MCP tool invocation (also mirrored to stdout)."""
    entry = {
        "tool": tool_name,
        "args": args,
        "result_status": result.get("status", "ok"),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    TOOL_CALL_LOG.append(entry)


def _not_found(entity: str) -> dict[str, Any]:
    return {"status": "not_found", "error": f"{entity} not found"}


def _wrap(tool_name: str, args: dict[str, Any], fn: Callable[[], dict[str, Any]]) -> dict[str, Any]:
    try:
        result = fn()
    except Exception as exc:  # defensive: tool layer never raises to callers
        result = {"status": "error", "error": str(exc)}
    _log_tool_call(tool_name, args, result)
    return result


# --------------------------------------------------------------------------
# Employee / VPN / Access reads
# --------------------------------------------------------------------------


def check_employee(db: Session, employee_id: str) -> dict[str, Any]:
    def run():
        emp = db.query(Employee).filter(Employee.employee_id == employee_id).first()
        if not emp:
            return _not_found("employee")
        return {
            "status": "ok",
            "employee_id": emp.employee_id,
            "name": emp.name,
            "email": emp.email,
            "department": emp.department,
            "role": emp.role,
            "manager": emp.manager,
            "employment_status": emp.status,
        }

    return _wrap("check_employee", {"employee_id": employee_id}, run)


def check_vpn(db: Session, employee_id: str) -> dict[str, Any]:
    def run():
        vpn = db.query(VpnStatus).filter(VpnStatus.employee_id == employee_id).first()
        if not vpn:
            return _not_found("vpn_status")
        return {
            "status": "ok",
            "employee_id": employee_id,
            "vpn_status": vpn.status,
            "enabled": vpn.enabled,
            "last_checked": vpn.last_checked.isoformat(),
            "expires_at": vpn.expires_at.isoformat(),
        }

    return _wrap("check_vpn", {"employee_id": employee_id}, run)


def reset_vpn(db: Session, employee_id: str) -> dict[str, Any]:
    def run():
        vpn = db.query(VpnStatus).filter(VpnStatus.employee_id == employee_id).first()
        if not vpn:
            return _not_found("vpn_status")
        vpn.status = "active"
        vpn.enabled = True
        vpn.last_checked = datetime.now(timezone.utc)
        vpn.expires_at = datetime.now(timezone.utc) + timedelta(days=90)
        db.commit()
        return {"status": "ok", "employee_id": employee_id, "action": "reset_vpn", "new_status": "active"}

    return _wrap("reset_vpn", {"employee_id": employee_id}, run)


def verify_vpn(db: Session, employee_id: str) -> dict[str, Any]:
    def run():
        vpn = db.query(VpnStatus).filter(VpnStatus.employee_id == employee_id).first()
        if not vpn:
            return _not_found("vpn_status")
        verified = vpn.status == "active" and vpn.enabled
        return {"status": "ok", "verified": verified, "vpn_status": vpn.status}

    return _wrap("verify_vpn", {"employee_id": employee_id}, run)


def check_application_access(db: Session, employee_id: str, application: str) -> dict[str, Any]:
    def run():
        row = (
            db.query(ApplicationAccess)
            .filter(
                ApplicationAccess.employee_id == employee_id,
                ApplicationAccess.application == application,
            )
            .first()
        )
        if not row:
            return {"status": "ok", "employee_id": employee_id, "application": application, "access": False, "role": "none"}
        return {
            "status": "ok",
            "employee_id": employee_id,
            "application": application,
            "access": row.access,
            "role": row.role,
            "last_updated": row.last_updated.isoformat(),
        }

    return _wrap("check_application_access", {"employee_id": employee_id, "application": application}, run)


def grant_application_access(db: Session, employee_id: str, application: str) -> dict[str, Any]:
    def run():
        row = (
            db.query(ApplicationAccess)
            .filter(
                ApplicationAccess.employee_id == employee_id,
                ApplicationAccess.application == application,
            )
            .first()
        )
        if not row:
            row = ApplicationAccess(employee_id=employee_id, application=application, access=False, role="none")
            db.add(row)
        row.access = True
        row.role = "standard"
        row.last_updated = datetime.now(timezone.utc)
        db.commit()
        return {"status": "ok", "employee_id": employee_id, "application": application, "access": True}

    return _wrap("grant_application_access", {"employee_id": employee_id, "application": application}, run)


def verify_application_access(db: Session, employee_id: str, application: str) -> dict[str, Any]:
    def run():
        row = (
            db.query(ApplicationAccess)
            .filter(
                ApplicationAccess.employee_id == employee_id,
                ApplicationAccess.application == application,
            )
            .first()
        )
        verified = bool(row and row.access)
        return {"status": "ok", "verified": verified}

    return _wrap("verify_application_access", {"employee_id": employee_id, "application": application}, run)


# --------------------------------------------------------------------------
# Policy retrieval (knowledge agent)
# --------------------------------------------------------------------------


def search_policy(db: Session, query: str) -> dict[str, Any]:
    def run():
        query_lower = query.lower()
        keywords = [w for w in query_lower.replace(",", " ").split() if len(w) > 2]
        policies = db.query(Policy).all()
        scored: list[tuple[int, Policy]] = []
        for p in policies:
            haystack = f"{p.title} {p.content} {p.category}".lower()
            score = sum(1 for kw in keywords if kw in haystack)
            if score > 0:
                scored.append((score, p))
        scored.sort(key=lambda t: t[0], reverse=True)
        if not scored:
            return {"status": "ok", "matches": []}
        return {
            "status": "ok",
            "matches": [
                {
                    "id": p.id,
                    "title": p.title,
                    "content": p.content,
                    "category": p.category,
                    "score": score,
                }
                for score, p in scored[:3]
            ],
        }

    return _wrap("search_policy", {"query": query}, run)


# --------------------------------------------------------------------------
# Tickets
# --------------------------------------------------------------------------


def create_ticket(db: Session, employee_id: str, title: str, description: str, priority: str = "medium") -> dict[str, Any]:
    def run():
        ticket = Ticket(
            employee_id=employee_id,
            title=title,
            description=description,
            priority=priority,
            status="open",
        )
        db.add(ticket)
        db.commit()
        db.refresh(ticket)
        return {"status": "ok", "ticket_id": ticket.id, "ticket_status": ticket.status}

    return _wrap("create_ticket", {"employee_id": employee_id, "title": title}, run)


def get_ticket(db: Session, ticket_id: int) -> dict[str, Any]:
    def run():
        ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket:
            return _not_found("ticket")
        return {
            "status": "ok",
            "ticket_id": ticket.id,
            "employee_id": ticket.employee_id,
            "title": ticket.title,
            "description": ticket.description,
            "ticket_status": ticket.status,
            "priority": ticket.priority,
        }

    return _wrap("get_ticket", {"ticket_id": ticket_id}, run)


def update_ticket(db: Session, ticket_id: int, status: str) -> dict[str, Any]:
    def run():
        ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket:
            return _not_found("ticket")
        ticket.status = status
        ticket.updated_at = datetime.now(timezone.utc)
        db.commit()
        return {"status": "ok", "ticket_id": ticket.id, "ticket_status": ticket.status}

    return _wrap("update_ticket", {"ticket_id": ticket_id, "status": status}, run)


# --------------------------------------------------------------------------
# Approvals (human-in-the-loop)
# --------------------------------------------------------------------------


def create_approval_request(
    db: Session,
    employee_id: str,
    action: str,
    reason: str,
    risk_level: str | None = None,
    request_id: str = "",
    payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    def run():
        level = risk_level or get_risk_level(action).value
        approval = ApprovalRequest(
            employee_id=employee_id,
            action=action,
            reason=reason,
            risk_level=level,
            status="pending",
            request_id=request_id,
            payload=json.dumps(payload or {}),
        )
        db.add(approval)
        db.commit()
        db.refresh(approval)
        return {
            "status": "ok",
            "approval_id": approval.id,
            "risk_level": approval.risk_level,
            "approval_status": approval.status,
        }

    return _wrap("create_approval_request", {"employee_id": employee_id, "action": action}, run)


def get_approval_request(db: Session, request_id: int) -> dict[str, Any]:
    def run():
        approval = db.query(ApprovalRequest).filter(ApprovalRequest.id == request_id).first()
        if not approval:
            return _not_found("approval_request")
        return {
            "status": "ok",
            "approval_id": approval.id,
            "employee_id": approval.employee_id,
            "action": approval.action,
            "reason": approval.reason,
            "risk_level": approval.risk_level,
            "approval_status": approval.status,
            "payload": json.loads(approval.payload or "{}"),
        }

    return _wrap("get_approval_request", {"request_id": request_id}, run)


def approve_request(db: Session, request_id: int) -> dict[str, Any]:
    def run():
        approval = db.query(ApprovalRequest).filter(ApprovalRequest.id == request_id).first()
        if not approval:
            return _not_found("approval_request")
        if approval.status != "pending":
            return {"status": "error", "error": f"approval already {approval.status}"}
        approval.status = "approved"
        approval.resolved_at = datetime.now(timezone.utc)
        db.commit()
        return {"status": "ok", "approval_id": approval.id, "approval_status": "approved"}

    return _wrap("approve_request", {"request_id": request_id}, run)


def reject_request(db: Session, request_id: int) -> dict[str, Any]:
    def run():
        approval = db.query(ApprovalRequest).filter(ApprovalRequest.id == request_id).first()
        if not approval:
            return _not_found("approval_request")
        if approval.status != "pending":
            return {"status": "error", "error": f"approval already {approval.status}"}
        approval.status = "rejected"
        approval.resolved_at = datetime.now(timezone.utc)
        db.commit()
        return {"status": "ok", "approval_id": approval.id, "approval_status": "rejected"}

    return _wrap("reject_request", {"request_id": request_id}, run)


def new_request_id() -> str:
    return uuid.uuid4().hex[:12]


def log_agent_event(
    db: Session,
    request_id: str,
    agent: str,
    event_type: str,
    message: str,
    status: str = "info",
) -> AgentEvent:
    event = AgentEvent(
        request_id=request_id,
        agent=agent,
        event_type=event_type,
        message=message,
        status=status,
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event
