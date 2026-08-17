"""Pydantic request/response models for the public API."""
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    employee_id: str = Field(..., min_length=1, max_length=32)
    message: str = Field(..., min_length=1, max_length=2000)


class PlanStepOut(BaseModel):
    step: int
    agent: str
    issue: str
    status: str  # pending | in_progress | done | escalated | blocked


class AgentEventOut(BaseModel):
    id: int
    request_id: str
    agent: str
    event_type: str
    message: str
    status: str
    timestamp: datetime

    class Config:
        from_attributes = True


class ApprovalRequestOut(BaseModel):
    id: int
    employee_id: str
    action: str
    reason: str
    risk_level: str
    status: str
    request_id: str
    created_at: datetime
    resolved_at: datetime | None = None

    class Config:
        from_attributes = True


class IssueResultOut(BaseModel):
    issue: str
    agent: str
    status: str  # resolved | pending_approval | escalated | failed
    detail: str
    verified: bool = False


class ChatResponse(BaseModel):
    request_id: str
    response: str
    status: str  # resolved | partially_resolved | pending_approval | escalated
    plan: list[PlanStepOut]
    events: list[AgentEventOut]
    approvals: list[ApprovalRequestOut]
    results: list[IssueResultOut]
    metrics: dict[str, Any]


class EmployeeOut(BaseModel):
    employee_id: str
    name: str
    email: str
    department: str
    role: str
    manager: str
    status: str

    class Config:
        from_attributes = True


class TicketOut(BaseModel):
    id: int
    employee_id: str
    title: str
    description: str
    status: str
    priority: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ApprovalDecisionRequest(BaseModel):
    decided_by: str = Field(default="admin")


class RequestStateOut(BaseModel):
    request_id: str
    status: str
    plan: list[PlanStepOut]
    results: list[IssueResultOut]
    metrics: dict[str, Any]
