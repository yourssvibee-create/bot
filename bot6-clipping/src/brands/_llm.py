"""Shared LLM helper for brand hook generation.

All three brands call this with their own system prompt + user payload.
Uses shared.llm.score_json so Groq -> Gemini -> OpenRouter failover is
inherited from scoring.virality. Fast models only — hook text is a
short structured completion, not a reasoning task.
"""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from shared.llm import score_json
from shared.logging import get_logger

log = get_logger("bot6.brands.llm")

_POOL = ["groq", "gemini", "openrouter"]


class _Hook(BaseModel):
    overlay_text: str = Field(..., max_length=70)
    title: str = Field(..., max_length=60)
    description: str = Field(..., max_length=280)


class HookTriplet(BaseModel):
    shock: _Hook
    mystery: _Hook
    payoff: _Hook


async def generate_triplet(
    *,
    system_prompt: str,
    speaker: str,
    moment_summary: str,
    transcript_excerpt: str,
) -> HookTriplet | None:
    """Return 3 hook variants or None on LLM failure. Caller should fall
    back to a deterministic template."""
    user = (
        f"Speaker/source: {speaker}\n"
        f"Viral moment: {moment_summary}\n"
        f"Transcript excerpt (first ~20s of clip):\n{transcript_excerpt[:800]}\n\n"
        "Produce three hook variants per the system rules. Each hook has:\n"
        "- overlay_text: burned on first 1-2s of clip (≤70 chars)\n"
        "- title: platform title, ≤60 chars, speaker name front-loaded if relevant\n"
        "- description: 1-2 lines, no hashtags (publisher appends)\n"
    )
    try:
        out = await score_json(
            system=system_prompt,
            user=user,
            schema=HookTriplet,
            pool=_POOL,
        )
        return out
    except Exception as e:  # noqa: BLE001 — upstream failover already tried; we just want a fallback
        log.warning("hook_triplet_llm_failed error=%s", e)
        return None
