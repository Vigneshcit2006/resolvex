"""In-memory store tracking the lifecycle of each employee request.

A chat request may pause on a human approval (e.g. granting payroll access).
This store lets the approval endpoint resume exactly that request once a
human approves or rejects it, without re-running the whole orchestration.

This is intentionally in-process/in-memory (not persisted) since ResolveX is
a single-instance hackathon demo; the durable system-of-record for approvals,
tickets, and events remains SQLite.
"""
from __future__ import annotations

import threading
from dataclasses import dataclass, field
from typing import Any


@dataclass
class RequestState:
    request_id: str
    employee_id: str
    message: str
    plan: list[dict[str, Any]]
    results: list[dict[str, Any]]
    metrics: dict[str, Any]
    status: str
    started_at: float


class RequestStore:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._requests: dict[str, RequestState] = {}
        self._approval_to_request: dict[int, dict[str, Any]] = {}

    def save(self, state: RequestState) -> None:
        with self._lock:
            self._requests[state.request_id] = state

    def get(self, request_id: str) -> RequestState | None:
        with self._lock:
            return self._requests.get(request_id)

    def link_approval(self, approval_id: int, request_id: str, issue: str) -> None:
        with self._lock:
            self._approval_to_request[approval_id] = {"request_id": request_id, "issue": issue}

    def resolve_approval_link(self, approval_id: int) -> dict[str, Any] | None:
        with self._lock:
            return self._approval_to_request.get(approval_id)


_store = RequestStore()


def get_request_store() -> RequestStore:
    return _store
