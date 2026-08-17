"""Optional ElevenLabs voice narration hook.

Entirely optional -- the application works with zero behavior difference
when ELEVENLABS_API_KEY is unset. When set, `synthesize()` returns a
placeholder payload today; wire up the real ElevenLabs TTS API call here
when voice narration of agent events becomes a priority.
"""
from __future__ import annotations

from typing import Any

from app.config import get_settings


class VoiceService:
    def __init__(self) -> None:
        self._settings = get_settings()

    @property
    def enabled(self) -> bool:
        return bool(self._settings.elevenlabs_api_key)

    def synthesize(self, text: str) -> dict[str, Any]:
        if not self.enabled:
            return {"status": "disabled", "reason": "ELEVENLABS_API_KEY not set"}
        # Real integration point: call ElevenLabs TTS API with self._settings.elevenlabs_api_key.
        return {"status": "not_implemented", "text": text}
