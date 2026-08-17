from __future__ import annotations

from fastapi import APIRouter

from app.config import get_settings

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health() -> dict:
    settings = get_settings()
    return {
        "status": "ok",
        "demo_mode": settings.demo_mode or not bool(settings.openai_api_key),
        "llm_configured": settings.llm_available,
        "mock_freshworks": settings.mock_freshworks,
    }
