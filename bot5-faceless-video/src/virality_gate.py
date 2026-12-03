"""Bot 5 ↔ shared.virality bridge.

Bot 5 already has a deterministic gate (`src.gate.virality`) that checks
hook length, cut cadence, etc. This module layers the LLM-driven
`shared.virality.score_video` on top — the render only passes when BOTH
gates approve. Also exposes `pick_bgm` so the renderer can request a
monetization-safe background track for the given niche.
"""
from __future__ import annotations

from typing import Any, Optional

from shared.logging import get_logger
from shared.virality import SCORE_REJECT_BELOW, pick_audio, score_video

log = get_logger("bot5.virality_gate")


def pick_bgm(*, niche_slug: str, runtime_sec: int, platform: str = "youtube") -> Optional[dict[str, Any]]:
    """Fetch a background-music row for this render. Safe-by-default: when
    runtime >60s (every long-form, and most Mysteries shorts) only
    monetization-safe audio is returned. Returns None if no match — caller
    falls back to the niche's self-licensed Pixabay/Edge-TTS music pack."""
    return pick_audio(
        platform=platform,
        niche=niche_slug,
        max_runtime_sec=runtime_sec,
        allow_copyrighted=False,
    )


def llm_score(
    *,
    niche_slug: str,
    platform: str,
    runtime_sec: int,
    hook_text: str,
    body_summary: str,
    audio_is_copyrighted: bool,
    audio_source: Optional[str] = None,
    cta: Optional[str] = None,
) -> dict[str, Any]:
    """Call the shared scorer. Returns {'score', 'axes', 'rationale',
    'recommendation'}. On LLM exhaustion returns a neutral pass-through so
    the deterministic gate remains the decider."""
    result = score_video(
        niche=niche_slug,
        platform=platform,
        runtime_sec=runtime_sec,
        hook_text=hook_text,
        body_summary=body_summary,
        audio_is_copyrighted=audio_is_copyrighted,
        audio_source=audio_source,
        captions_burned_in=True,
        first_frame_overlay=hook_text,
        cta=cta,
    )
    if result is None:
        log.warning("llm_scorer_unavailable_neutral_pass")
        return {"score": 70, "axes": {}, "rationale": "llm unavailable — neutral pass",
                "recommendation": "publish"}
    return result


def gate_combined(
    *,
    deterministic_passed: bool,
    deterministic_score: int,
    niche_slug: str,
    platform: str,
    runtime_sec: int,
    hook_text: str,
    body_summary: str,
    audio_is_copyrighted: bool,
    audio_source: Optional[str] = None,
    cta: Optional[str] = None,
) -> dict[str, Any]:
    """AND the deterministic gate with the LLM gate. Returns a dict suitable
    for logging into bot5_renders.gate_reasons."""
    if not deterministic_passed:
        return {
            "passed": False,
            "reason": "deterministic_gate_failed",
            "deterministic_score": deterministic_score,
            "llm_skipped": True,
        }
    llm = llm_score(
        niche_slug=niche_slug, platform=platform, runtime_sec=runtime_sec,
        hook_text=hook_text, body_summary=body_summary,
        audio_is_copyrighted=audio_is_copyrighted, audio_source=audio_source, cta=cta,
    )
    passed = llm["score"] >= SCORE_REJECT_BELOW
    return {
        "passed": passed,
        "deterministic_score": deterministic_score,
        "llm_score": llm["score"],
        "llm_axes": llm.get("axes") or {},
        "llm_rationale": llm.get("rationale"),
        "recommendation": llm.get("recommendation"),
    }
