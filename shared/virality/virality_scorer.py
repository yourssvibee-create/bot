"""LLM-based pre-publish virality gate.

Every finished video is passed through `score_video(...)` before the
platform adapter is called. Returns a 0-100 score + rationale + per-axis
breakdown. Caller rejects publish when score < SCORE_REJECT_BELOW (70).

Axes (each 0-100, uniformly weighted):
    hook_strength     — stops scroll in first 2 seconds
    retention_shape   — pacing, visual variety, mute-test pass
    niche_fit         — matches the channel's identity/promise
    monetization_safe — ≤60s if copyrighted audio; no claim risk otherwise
    cta_clarity       — viewer knows what to do next (save / follow / click)
"""
from __future__ import annotations

import asyncio
from typing import Optional

from pydantic import BaseModel, Field

from shared.llm import LLMExhaustedError, score_json
from shared.logging import get_logger

log = get_logger("shared.virality.scorer")

SCORE_REJECT_BELOW = 70


class AxisScores(BaseModel):
    hook_strength: int = Field(..., ge=0, le=100)
    retention_shape: int = Field(..., ge=0, le=100)
    niche_fit: int = Field(..., ge=0, le=100)
    monetization_safe: int = Field(..., ge=0, le=100)
    cta_clarity: int = Field(..., ge=0, le=100)


class ViralityScore(BaseModel):
    score: int = Field(..., ge=0, le=100)
    axes: AxisScores
    rationale: str = Field(..., max_length=600)
    recommendation: str = Field(..., description="publish | revise | reject")


def _system_prompt() -> str:
    return (
        "You are a hard-nosed social media editor. Score finished short-form "
        "videos on a 0-100 virality scale, honest and specific. A score of "
        "70 is the minimum publish bar. Scores of 85+ are rare. "
        "Penalize: slow starts, voice-over-only clips with no visual change, "
        "generic hooks, unclear CTAs, copyrighted audio on >60s runtime, "
        "captions that aren't burned in (92% watch muted). "
        "Reward: a first-frame overlay that frames a question or stake, "
        "pacing with cuts every 2-4 seconds, a clear ask at the close."
    )


def _user_prompt(
    *,
    niche: str,
    platform: str,
    runtime_sec: int,
    hook_text: str,
    body_summary: str,
    audio_is_copyrighted: bool,
    audio_source: Optional[str],
    captions_burned_in: bool,
    first_frame_overlay: Optional[str],
    cta: Optional[str],
) -> str:
    return (
        f"Niche: {niche}\n"
        f"Platform: {platform}\n"
        f"Runtime: {runtime_sec}s\n"
        f"Hook (spoken or overlayed first 2s): {hook_text}\n"
        f"Body summary: {body_summary}\n"
        f"Audio source: {audio_source or 'unknown'} "
        f"(copyrighted={audio_is_copyrighted})\n"
        f"Captions burned in: {captions_burned_in}\n"
        f"First-frame text overlay: {first_frame_overlay or '(none)'}\n"
        f"CTA: {cta or '(none)'}\n\n"
        "Score this clip. Fail hard on: copyrighted audio with runtime > 60s "
        "(monetization_safe <= 30); no burned-in captions (retention_shape "
        "<= 50); no first-frame overlay on TikTok/Reels (hook_strength "
        "<= 55). Recommendation: publish (>=70), revise (55-69), reject (<55)."
    )


async def _score_async(**kwargs) -> Optional[ViralityScore]:
    try:
        return await score_json(
            _system_prompt(),
            _user_prompt(**kwargs),
            ViralityScore,
            temperature=0.2,
        )
    except LLMExhaustedError as e:
        log.warning("scorer_llm_exhausted", extra={"err": str(e)[:200]})
        return None


def score_video(
    *,
    niche: str,
    platform: str,
    runtime_sec: int,
    hook_text: str,
    body_summary: str,
    audio_is_copyrighted: bool,
    audio_source: Optional[str] = None,
    captions_burned_in: bool = True,
    first_frame_overlay: Optional[str] = None,
    cta: Optional[str] = None,
) -> Optional[dict]:
    """Sync wrapper returning the score as a plain dict, or None if the LLM
    chain is exhausted. Caller checks `result['score'] >= SCORE_REJECT_BELOW`
    before dispatching to the platform adapter. Also hard-blocks when
    copyrighted audio is paired with >60s runtime (deterministic gate, not
    LLM-dependent)."""
    # Deterministic pre-gate: never let copyrighted audio over 60s publish.
    if audio_is_copyrighted and runtime_sec > 60:
        return {
            "score": 0,
            "axes": {
                "hook_strength": 0, "retention_shape": 0, "niche_fit": 0,
                "monetization_safe": 0, "cta_clarity": 0,
            },
            "rationale": (
                "Hard gate: copyrighted audio with runtime > 60s. TikTok "
                "Creator Rewards disqualifies lip-sync / copyrighted music "
                ">60s; YouTube Shorts blocks any Short >60s under an active "
                "Content ID claim globally."
            ),
            "recommendation": "reject",
        }
    result = asyncio.run(_score_async(
        niche=niche, platform=platform, runtime_sec=runtime_sec,
        hook_text=hook_text, body_summary=body_summary,
        audio_is_copyrighted=audio_is_copyrighted, audio_source=audio_source,
        captions_burned_in=captions_burned_in,
        first_frame_overlay=first_frame_overlay, cta=cta,
    ))
    return None if result is None else result.model_dump()
