"""Human-in-the-loop approval endpoints.

Approving a HIGH/CRITICAL request resumes the paused agent workflow: the
access agent's action is executed, the verification agent independently
confirms it, and the originating request's status is recomputed.
"""
from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.agents.orchestrator import IssueResult, compute_overall_status
from app.agents.verification_agent import VerificationAgent
from app.database import get_db
from app.demo.request_store import get_request_store
from app.models import ApprovalRequest
from app.schemas.api import ApprovalRequestOut
from app.services.tool_client import ToolClient

logger = logging.getLogger("resolvex.approvals")
router = APIRouter(prefix="/api/approvals", tags=["approvals"])


@router.get("", response_model=list[ApprovalRequestOut])
def list_approvals(db: Session = Depends(get_db)) -> list[ApprovalRequestOut]:
    approvals = db.query(ApprovalRequest).order_by(ApprovalRequest.id.desc()).all()
    return [ApprovalRequestOut.model_validate(a) for a in approvals]


def _resume_request(db: Session, approval_id: int, approved: bool) -> None:
    """After a human decision, update the originating request's tracked state (if any)."""
    link = get_request_store().resolve_approval_link(approval_id)
    if not link:
        return

    state = get_request_store().get(link["request_id"])
    if not state:
        return

    tools = ToolClient(db)
    issue = link["issue"]

    for r in state.results:
        if r.get("issue") != issue or r.get("approval_id") != approval_id:
            continue

        if not approved:
            r["status"] = "escalated"
            r["detail"] = "Access request was rejected by an administrator."
            tools.log_event(state.request_id, "access_agent", "rejected", f"Approval for '{issue}' rejected — access not granted.", "error")
            ticket = tools.create_ticket(
                employee_id=state.employee_id,
                title=f"Access request rejected: {issue}",
                description=f"Human administrator rejected the {issue} access request for {state.employee_id}.",
                priority="medium",
            )
            r["detail"] += f" Ticket #{ticket.get('ticket_id')} created for follow-up."
            break

        tools.log_event(state.request_id, "access_agent", "approved", f"Approval granted for '{issue}' — proceeding with access grant.", "success")
        grant = tools.grant_application_access(state.employee_id, issue)
        if grant.get("status") != "ok":
            r["status"] = "failed"
            r["detail"] = "Access grant failed after approval."
            break

        verifier = VerificationAgent(tools, state.request_id)
        verified = verifier.verify_application_access(state.employee_id, issue)
        r["status"] = "resolved" if verified else "failed"
        r["verified"] = verified
        r["detail"] = (
            f"{issue.title()} access granted and verified after human approval."
            if verified
            else f"{issue.title()} access grant did not verify successfully after approval."
        )
        break

    state.status = compute_overall_status(
        [IssueResult(issue=r["issue"], agent=r["agent"], status=r["status"], detail=r["detail"], verified=r.get("verified", False)) for r in state.results]
    )
    get_request_store().save(state)


@router.post("/{approval_id}/approve", response_model=ApprovalRequestOut)
def approve(approval_id: int, db: Session = Depends(get_db)) -> ApprovalRequestOut:
    tools = ToolClient(db)
    result = tools.approve_request(approval_id)
    if result.get("status") == "not_found":
        raise HTTPException(status_code=404, detail="Approval request not found.")
    if result.get("status") == "error":
        raise HTTPException(status_code=409, detail=result.get("error", "Could not approve this request."))

    try:
        _resume_request(db, approval_id, approved=True)
    except Exception:
        logger.exception("Failed to resume request after approval %s", approval_id)

    approval = db.query(ApprovalRequest).filter(ApprovalRequest.id == approval_id).first()
    return ApprovalRequestOut.model_validate(approval)


@router.post("/{approval_id}/reject", response_model=ApprovalRequestOut)
def reject(approval_id: int, db: Session = Depends(get_db)) -> ApprovalRequestOut:
    tools = ToolClient(db)
    result = tools.reject_request(approval_id)
    if result.get("status") == "not_found":
        raise HTTPException(status_code=404, detail="Approval request not found.")
    if result.get("status") == "error":
        raise HTTPException(status_code=409, detail=result.get("error", "Could not reject this request."))

    try:
        _resume_request(db, approval_id, approved=False)
    except Exception:
        logger.exception("Failed to resume request after rejection %s", approval_id)

    approval = db.query(ApprovalRequest).filter(ApprovalRequest.id == approval_id).first()
    return ApprovalRequestOut.model_validate(approval)
