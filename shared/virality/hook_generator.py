"""LLM-driven hook variants.

Shorts with a strong hook in the first 2 seconds retain ~19% more viewers.
This module generates 5–7 hook candidates per video, scored and ranked
so the renderer can pick one (or render the top N for A/B testing).

Uses shared.llm (groq → gemini → nvidia → openrouter fallback chain).
"""
from __future__ import annotations

import asyncio
from typing import Optional

from pydantic import BaseModel, Field

from shared.llm import LLMExhaustedError, score_json
from shared.logging import get_logger

log = get_logger("shared.virality.hooks")

_NICHE_RULES = {
    "mysteries": (
        "Open with the stakes or anomaly, NOT the setup. "
        "Good: 'An entire colony vanished, leaving one word carved on a post.' "
        "Bad: 'In 1587, settlers arrived at Roanoke Island...'"
    ),
    "stoicism": (
        "Open with the problem the viewer is feeling, NOT the philosopher. "
        "Good: 'You are angry at something you cannot control.' "
        "Bad: 'Marcus Aurelius once said...'"
    ),
    "wealth": (
        "Open with the specific actionable promise or counterintuitive truth. "
        "Good: 'This 2-minute rule ends procrastination.' "
        "Good: 'Nobody is coming to save you. Here's why that's good news.'"
    ),
    "viralclips": (
        "Open with a question overlay that frames the clip's insight. "
        "Good: 'Why do most startups die at 2M ARR?' "
        "Bad: cold-opening the speaker mid-sentence."
    ),
    "gta6vault": (
        "Open with the emotional beat or iconic moment, text first. "
        "Good: 'The last time we'll ever see Franklin.' "
    ),
    "controversies": (
        "Open with the stance, cold open, no music. "
        "Good: 'I think [X] is wrong. Here's why.' "
    ),
    "tts_affiliate": (
        "Hook (0-3s) stops the scroll with benefit or problem, not product. "
        "Good: 'This saved me 30 minutes every morning.' "
        "Good: 'If your cables always look like this...'"
    ),
}


class Hook(BaseModel):
    text: str = Field(..., min_length=5, max_length=140)
    style: str = Field(..., description="question | stakes | stat | counterintuitive | problem | reveal")
    score: int = Field(..., ge=0, le=100, description="model's self-rated stop-scroll strength")


class HookSet(BaseModel):
    hooks: list[Hook] = Field(..., min_length=5, max_length=7)


async def _generate_async(
    *,
    niche: str,
    topic: str,
    n: int = 6,
    platform: Optional[str] = None,
) -> list[Hook]:
    niche_rule = _NICHE_RULES.get(niche.lower(), _NICHE_RULES["wealth"])
    platform_note = (
        f"Target platform: {platform}. "
        "For TikTok, prefer question overlays. For YouTube Shorts, prefer "
        "declarative/stakes openers. For Reels, lead with the visual reaction."
        if platform else ""
    )
    system = (
        "You write cold-open hooks for faceless short-form video. "
        "You generate variants that stop the scroll in the first 1-2 seconds. "
        "You never open with 'In 19XX', 'Today I will talk about', or the "
        "philosopher's/academic's name. You never use clickbait that the "
        "video can't deliver on."
    )
    user = (
        f"Niche: {niche}\n"
        f"Niche rule: {niche_rule}\n"
        f"{platform_note}\n"
        f"Video topic: {topic}\n\n"
        f"Produce exactly {n} hook variants. Each hook is ≤140 characters, "
        f"written to be spoken OR shown as a text overlay in the first frame. "
        f"Each hook has a 'style' from: question, stakes, stat, "
        f"counterintuitive, problem, reveal. Score each 0-100 on stop-scroll "
        f"strength; be honest — 60-85 is normal, 90+ is rare."
    )
    try:
        result: HookSet = await score_json(system, user, HookSet, temperature=0.9)
    except LLMExhaustedError as e:
        log.warning("hook_llm_exhausted", extra={"err": str(e)[:200]})
        return []
    # Clamp to requested size and sort descending by score.
    hooks = sorted(result.hooks, key=lambda h: h.score, reverse=True)[:n]
    return hooks


def generate_hooks(
    *,
    niche: str,
    topic: str,
    n: int = 6,
    platform: Optional[str] = None,
) -> list[dict]:
    """Sync wrapper; returns a list of dicts ready for DB insert or renderer."""
    hooks = asyncio.run(
        _generate_async(niche=niche, topic=topic, n=n, platform=platform)
    )
    return [h.model_dump() for h in hooks]
