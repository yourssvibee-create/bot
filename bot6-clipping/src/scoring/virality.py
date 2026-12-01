"""Layer 4 — LLM virality scorer.

Asks a structured-output LLM to rate a clipped transcript window on the
one metric that matters: will people watch to the end and share it. Uses
shared.llm.score_json so it fails over Groq -> Gemini -> OpenRouter
automatically; the pool is restricted here because long-form virality
calls want a fast model, not an "accurate" one.

Output is written back to bot6_candidates.llm_virality_score. Candidates
scoring below VIRALITY_FLOOR (0.50) are flipped to 'dead' with a reason;
survivors stay 'scored' and wait for Telegram approval (Session 5).
"""
from __future__ import annotations

import asyncio
from typing import List, Optional

from pydantic import BaseModel, Field

from shared.db import execute, fetch_all
from shared.llm import score_json
from shared.logging import get_logger

log = get_logger("bot6.scoring.virality")

VIRALITY_FLOOR = 0.50
POOL = ["groq", "openrouter", "gemini"]  # order: cheap+fast first

_SYSTEM = (
    "You are rating short-form social video clips for one axis: viral "
    "potential on TikTok / Reels / YouTube Shorts. A 'viral' clip (1.0) "
    "hooks in the first 2 seconds, builds tension or delivers payoff "
    "within 60 seconds, and gives viewers something to share "
    "(controversy, shock, insight, laugh, strong emotion). A 0.0 clip "
    "is a slow ramble, inside-joke, or self-referential talk-show chatter. "
    "Return ONLY the JSON object the schema requires."
)


class ViralityRating(BaseModel):
    score: float = Field(ge=0.0, le=1.0)
    hook_quality: float = Field(ge=0.0, le=1.0, description="first 2s strength")
    payoff: float = Field(ge=0.0, le=1.0, description="is there a clear moment")
    shareability: float = Field(ge=0.0, le=1.0, description="would someone send this")
    reason: str = Field(max_length=200)


async def _rate_one(brand: str, transcript_snippet: str) -> Optional[ViralityRating]:
    user = (
        f"Brand/vibe: {brand}\n"
        f"Transcript window (spoken content of the clip):\n"
        f"---\n{transcript_snippet.strip()}\n---\n"
        f"Rate this clip now."
    )
    try:
        return await score_json(_SYSTEM, user, ViralityRating,
                                temperature=0.0, max_tokens=400, pool=POOL)
    except Exception as e:  # noqa: BLE001
        log.warning("llm score failed: %s", e)
        return None


def score_candidate_sync(candidate_id: str, brand: str, transcript_snippet: str) -> Optional[ViralityRating]:
    if not transcript_snippet or not transcript_snippet.strip():
        return None
    return asyncio.run(_rate_one(brand, transcript_snippet))


def score_batch(limit: int) -> int:
    """Rate N survivors that have a transcript but no LLM score yet."""
    rows = fetch_all(
        "SELECT id, brand, transcript_snippet FROM bot6_candidates "
        "WHERE status='scored' AND signals_met >= 2 "
        "  AND llm_virality_score IS NULL "
        "  AND transcript_snippet IS NOT NULL "
        "ORDER BY discovered_at DESC LIMIT %s",
        (limit,),
    )
    passed = 0
    for r in rows:
        rating = score_candidate_sync(str(r["id"]), r["brand"], r["transcript_snippet"])
        if not rating:
            execute(
                "UPDATE bot6_candidates SET llm_virality_score = 0.0, "
                "rejection_reason='llm_score_failed' WHERE id=%s",
                (r["id"],),
            )
            continue

        if rating.score < VIRALITY_FLOOR:
            execute(
                "UPDATE bot6_candidates SET llm_virality_score=%s, "
                "status='dead', rejection_reason=%s WHERE id=%s",
                (rating.score, f"llm_below_floor: {rating.reason[:180]}", r["id"]),
            )
        else:
            execute(
                "UPDATE bot6_candidates SET llm_virality_score=%s WHERE id=%s",
                (rating.score, r["id"]),
            )
            passed += 1
        log.info("cand=%s score=%.2f hook=%.2f payoff=%.2f share=%.2f -> %s",
                 r["id"], rating.score, rating.hook_quality, rating.payoff,
                 rating.shareability, "PASS" if rating.score >= VIRALITY_FLOOR else "DROP")
    return passed
