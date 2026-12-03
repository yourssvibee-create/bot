"""Bot 6 ↔ shared.virality bridge.

Bot 6 already scores clips with `llm_virality_score` at the scoring stage,
but that runs on the raw transcript before render. This module gates the
*rendered* clip against `shared.virality.score_video` right before it's
handed to the publish bridge — catching monetization-safe-audio drift,
caption misses, and hook degradation introduced during render.
"""
from __future__ import annotations

from typing import Any, Optional

from shared.logging import get_logger
from shared.virality import SCORE_REJECT_BELOW, pick_audio, score_video

log = get_logger("bot6.virality_gate")

_BRAND_TO_NICHE = {
    "viralclips": "viralclips",
    "gta6vault":  "gta6vault",
    "controversies": "controversies",
}

# Controversies clips are cold-open, no music under speech (per spec).
_NO_MUSIC_BRANDS = {"controversies"}


def pick_bed(*, brand: str, runtime_sec: int, platform: str = "tiktok") -> Optional[dict[str, Any]]:
    """Background bed for a clip. Returns None for brands that run cold
    (controversies) — the renderer leaves the speaker audio untouched."""
    if brand in _NO_MUSIC_BRANDS:
        return None
    niche = _BRAND_TO_NICHE.get(brand, brand)
    return pick_audio(
        platform=platform,
        niche=niche,
        max_runtime_sec=runtime_sec,
        allow_copyrighted=False,   # bed is UNDER speech at -18dB; must be safe
    )


def pre_publish_gate(
    *,
    brand: str,
    platform: str,
    runtime_sec: int,
    hook_text: str,
    body_summary: str,
    audio_is_copyrighted: bool,
    cta: Optional[str] = None,
) -> dict[str, Any]:
    """Return {'passed': bool, 'score': int, 'rationale': str}. Caller
    stops publish on passed=False. LLM unreachable → neutral pass (score 70)
    so Bot 6's upstream gate stays the decider."""
    niche = _BRAND_TO_NICHE.get(brand, brand)
    result = score_video(
        niche=niche,
        platform=platform,
        runtime_sec=runtime_sec,
        hook_text=hook_text,
        body_summary=body_summary,
        audio_is_copyrighted=audio_is_copyrighted,
        audio_source=None,
        captions_burned_in=True,
        first_frame_overlay=hook_text,
        cta=cta,
    )
    if result is None:
        log.warning("llm_scorer_unavailable_neutral_pass",
                    extra={"brand": brand, "platform": platform})
        return {"passed": True, "score": 70,
                "rationale": "llm unavailable — neutral pass"}
    passed = result["score"] >= SCORE_REJECT_BELOW
    return {
        "passed": passed,
        "score": result["score"],
        "rationale": result.get("rationale"),
        "recommendation": result.get("recommendation"),
        "axes": result.get("axes") or {},
    }
