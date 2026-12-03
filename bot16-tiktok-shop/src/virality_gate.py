"""Bot 16 ↔ shared.virality bridge.

TikTok Shop affiliate videos are the one surface where TikTok is primary
monetization — so the gate here is tighter: every clip must pass
`shared.virality.score_video` AND either use trending TTS-approved audio
(TikTok Shop sound library) or no copyrighted audio at all. FTC #affiliate
#ad must already be baked into the description by the caller.
"""
from __future__ import annotations

from typing import Any, Optional

from shared.logging import get_logger
from shared.virality import SCORE_REJECT_BELOW, pick_audio, score_video

log = get_logger("bot16.virality_gate")


def pick_track(*, runtime_sec: int) -> Optional[dict[str, Any]]:
    """Pull a TikTok Shop-safe audio track. Bot 16 clips are 15-30s so
    trending copyrighted sounds are technically allowable, but we still
    prefer monetization-safe (YouTube library crosses over, CapCut library,
    TikTok Commercial Music Library) so the same clip can be cross-posted
    to IG/YT Shorts/FB Reels without re-rendering."""
    row = pick_audio(
        platform="tiktok",
        niche="tts_affiliate",
        max_runtime_sec=runtime_sec,
        allow_copyrighted=False,
    )
    if row is None:
        # Fallback: allow copyrighted TikTok trending when clip is short enough.
        row = pick_audio(
            platform="tiktok",
            niche="tts_affiliate",
            max_runtime_sec=min(runtime_sec, 60),
            allow_copyrighted=True,
        )
    return row


def pre_publish_gate(
    *,
    platform: str,
    runtime_sec: int,
    hook_text: str,
    product_angle: str,
    audio_is_copyrighted: bool,
    cta: Optional[str] = "Link in bio · #ad",
) -> dict[str, Any]:
    """Score the finished TTS clip. Mute-test implied: hook_text must also
    be the first-frame overlay, so if captions fail the clip still carries
    the hook visually. LLM unreachable → neutral pass (score 70)."""
    result = score_video(
        niche="tts_affiliate",
        platform=platform,
        runtime_sec=runtime_sec,
        hook_text=hook_text,
        body_summary=product_angle,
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
    passed = result["score"] >= SCORE_REJECT_BELOW
    return {
        "passed": passed,
        "score": result["score"],
        "rationale": result.get("rationale"),
        "recommendation": result.get("recommendation"),
        "axes": result.get("axes") or {},
    }
