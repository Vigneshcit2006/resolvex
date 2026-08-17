"""GET endpoints for inspecting a previously-submitted request's state and event trail."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.demo.request_store import get_request_store
from app.models import AgentEvent
from app.schemas.api import AgentEventOut, IssueResultOut, PlanStepOut, RequestStateOut

router = APIRouter(prefix="/api/requests", tags=["requests"])


@router.get("/{request_id}", response_model=RequestStateOut)
def get_request(request_id: str) -> RequestStateOut:
    state = get_request_store().get(request_id)
    if not state:
        raise HTTPException(status_code=404, detail="Request not found.")
    return RequestStateOut(
        request_id=state.request_id,
        status=state.status,
        plan=[PlanStepOut(**s) for s in state.plan],
        results=[IssueResultOut(**{k: v for k, v in r.items() if k != "approval_id"}) for r in state.results],
        metrics=state.metrics,
    )


@router.get("/{request_id}/events", response_model=list[AgentEventOut])
def get_request_events(request_id: str, db: Session = Depends(get_db)) -> list[AgentEventOut]:
    events = (
        db.query(AgentEvent)
        .filter(AgentEvent.request_id == request_id)
        .order_by(AgentEvent.id.asc())
        .all()
    )
    if not events:
        raise HTTPException(status_code=404, detail="No events found for this request.")
    return [AgentEventOut.model_validate(e) for e in events]
