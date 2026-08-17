"""Configurable, OpenAI-compatible LLM client with a deterministic fallback.

When DEMO_MODE=true or no OPENAI_API_KEY is configured, callers should use
the deterministic rule-based logic in app/agents (this keeps the hackathon
demo 100% reliable). When a real key is present, LLMService can be used by
agents to do free-form natural-language understanding instead.
"""
from __future__ import annotations

import json
from typing import Any

import httpx

from app.config import get_settings

_CHAT_COMPLETIONS_PATH = "/chat/completions"
_DEFAULT_BASE_URL = "https://api.openai.com/v1"


class LLMUnavailableError(RuntimeError):
    pass


class LLMService:
    def __init__(self) -> None:
        self._settings = get_settings()

    @property
    def available(self) -> bool:
        return self._settings.llm_available

    def complete_json(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        """Ask the LLM for a JSON object response. Raises LLMUnavailableError on any failure."""
        if not self.available:
            raise LLMUnavailableError("LLM not configured; use DEMO_MODE deterministic logic instead")
        try:
            response = httpx.post(
                f"{_DEFAULT_BASE_URL}{_CHAT_COMPLETIONS_PATH}",
                headers={"Authorization": f"Bearer {self._settings.openai_api_key}"},
                json={
                    "model": self._settings.openai_model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "response_format": {"type": "json_object"},
                    "temperature": 0.1,
                },
                timeout=20.0,
            )
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
            return json.loads(content)
        except Exception as exc:  # network error, bad response, malformed JSON, etc.
            raise LLMUnavailableError(str(exc)) from exc


_llm_service_singleton: LLMService | None = None


def get_llm_service() -> LLMService:
    global _llm_service_singleton
    if _llm_service_singleton is None:
        _llm_service_singleton = LLMService()
    return _llm_service_singleton
