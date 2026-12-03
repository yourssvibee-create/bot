"""Bot 2 ↔ shared.virality bridge.

Bot 2's daily reels + long-form run through this gate before the router
hands them to API/Playwright adapters. Short-form video content types
(reel, long_form_video, short_form_video) are gated; text-only tweets,
Reddit posts and LinkedIn carousels bypass the gate (captions in those
places are the post itself, not a mute-test proxy).
"""
from __future__ import annotations

from typing import Any, Optional

from shared.logging import get_logger
from shared.virality import SCORE_REJECT_BELOW, pick_audio, score_video

log = get_logger("bot2.virality_gate")

_VIDEO_CONTENT_TYPES = {"reel", "short_form_video", "long_form_video", "shorts"}
_VIDEO_PLATFORMS = {
    "tiktok": "tiktok", "youtube": "youtube_shorts", "instagram": "ig_reels",
    "facebook": "fb_reels", "threads": "ig_reels",
}


def is_video(content_type: str) -> bool:
    return (content_type or "").lower() in _VIDEO_CONTENT_TYPES


def pick_bgm(*, platform: str, runtime_sec: int) -> Optional[dict[str, Any]]:
    """Daily reels use a neutral 'wealth'-flavored mood by default (bold,
    bouncy) — brand feel of the Ominvo channel. Safe-by-default audio."""
    return pick_audio(
        platform=platform,
        niche="wealth",
        max_runtime_sec=runtime_sec,
        allow_copyrighted=False,
    )


def pre_publish_gate(
    *,
    platform: str,
    content_type: str,
    runtime_sec: int,
    hook_text: str,
    body_summary: str,
    audio_is_copyrighted: bool,
    cta: Optional[str] = None,
) -> dict[str, Any]:
    """Return {'passed': bool, ...}. Text content auto-passes; video content
    goes through the LLM scorer. Copyrighted audio + runtime >60s is a hard
    reject handled inside score_video itself."""
    if not is_video(content_type):
        return {"passed": True, "score": 100, "reason": "non-video bypass"}
    scorer_platform = _VIDEO_PLATFORMS.get(platform.lower(), platform.lower())
    result = score_video(
        niche="wealth",
        platform=scorer_platform,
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
        log.warning("llm_scorer_unavailable_neutral_pass", extra={"platform": platform})
        return {"passed": True, "score": 70,
                "rationale": "llm unavailable — neutral pass"}
    return {
        "passed": result["score"] >= SCORE_REJECT_BELOW,
        "score": result["score"],
        "rationale": result.get("rationale"),
        "recommendation": result.get("recommendation"),
        "axes": result.get("axes") or {},
    }
