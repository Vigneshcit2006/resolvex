"""Freshworks integration abstraction (Track 1).

FreshworksService defines the interface ResolveX uses for ticketing.
MockFreshworksService is a clean local stand-in used whenever
MOCK_FRESHWORKS=true (the default) -- it mirrors tickets into the local
SQLite `tickets` table so the rest of the app works identically with or
without real Freshworks credentials.

To wire up real Freshworks Agent Studio / MCP once hackathon credentials are
issued: implement RealFreshworksService below using the official Freshworks
API/SDK, set MOCK_FRESHWORKS=false, and populate FRESHWORKS_DOMAIN /
FRESHWORKS_API_KEY in .env. No other application code needs to change
because callers only depend on the FreshworksService interface.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from sqlalchemy.orm import Session

from app.config import get_settings
from mcp_server import tools as _tools


class FreshworksService(ABC):
    @abstractmethod
    def create_ticket(self, employee_id: str, title: str, description: str, priority: str = "medium") -> dict[str, Any]:
        ...

    @abstractmethod
    def update_ticket(self, ticket_id: int, status: str) -> dict[str, Any]:
        ...

    @abstractmethod
    def get_ticket(self, ticket_id: int) -> dict[str, Any]:
        ...


class MockFreshworksService(FreshworksService):
    """Local mock: stores tickets in SQLite, tagged so it's obvious this is not live Freshworks."""

    def __init__(self, db: Session):
        self._db = db

    def create_ticket(self, employee_id: str, title: str, description: str, priority: str = "medium") -> dict[str, Any]:
        result = _tools.create_ticket(self._db, employee_id, f"[MOCK-FRESHWORKS] {title}", description, priority)
        result["provider"] = "mock_freshworks"
        return result

    def update_ticket(self, ticket_id: int, status: str) -> dict[str, Any]:
        result = _tools.update_ticket(self._db, ticket_id, status)
        result["provider"] = "mock_freshworks"
        return result

    def get_ticket(self, ticket_id: int) -> dict[str, Any]:
        result = _tools.get_ticket(self._db, ticket_id)
        result["provider"] = "mock_freshworks"
        return result


def get_freshworks_service(db: Session) -> FreshworksService:
    settings = get_settings()
    if settings.mock_freshworks or not settings.freshworks_api_key:
        return MockFreshworksService(db)
    # Real integration point: raise until implemented against official Freshworks docs.
    raise NotImplementedError(
        "Real Freshworks integration requires official API docs/credentials. "
        "Set MOCK_FRESHWORKS=true for local development."
    )
