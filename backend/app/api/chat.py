"""POST /api/chat -- the single entry point for an employee's natural-language request."""
from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.agents.orchestrator import Orchestrator
from app.database import get_db
from app.schemas.api import AgentEventOut, ApprovalRequestOut, ChatRequest, ChatResponse, IssueResultOut, PlanStepOut
from app.services.tool_client import ToolClient
from mcp_server.tools import new_request_id

logger = logging.getLogger("resolvex.chat")
router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)) -> ChatResponse:
    request_id = new_request_id()
    tools = ToolClient(db)

    try:
        orchestrator = Orchestrator(tools, request_id)
        outcome = orchestrator.handle(request.employee_id, request.message)
    except Exception:
        logger.exception("Unhandled error while processing chat request %s", request_id)
        raise HTTPException(status_code=500, detail="ResolveX encountered an internal error processing your request.")

    from app.models import AgentEvent, ApprovalRequest

    events = (
        db.query(AgentEvent)
        .filter(AgentEvent.request_id == request_id)
        .order_by(AgentEvent.id.asc())
        .all()
    )
    approvals = (
        db.query(ApprovalRequest)
        .filter(ApprovalRequest.request_id == request_id)
        .order_by(ApprovalRequest.id.asc())
        .all()
    )

    return ChatResponse(
        request_id=outcome.request_id,
        response=outcome.response,
        status=outcome.status,
        plan=[PlanStepOut(**step.__dict__) for step in outcome.plan],
        events=[AgentEventOut.model_validate(e) for e in events],
        approvals=[ApprovalRequestOut.model_validate(a) for a in approvals],
        results=[IssueResultOut(issue=r.issue, agent=r.agent, status=r.status, detail=r.detail, verified=r.verified) for r in outcome.results],
        metrics=outcome.metrics,
    )
