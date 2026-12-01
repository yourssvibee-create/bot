"""Hook variant generator — 3 opening lines per clip for A/B testing.

Short-form posts live or die on their first 2 seconds of on-screen copy.
We ask the LLM to produce 3 maximally-different hook styles for the same
transcript window:
    A — curiosity gap        ("Nobody talks about this...")
    B — shock / cold open    ("He actually said THIS on live TV")
    C — insider / authority  ("What this leak actually means")

Output is persisted to bot6_clips.hook_variants as JSONB and the operator
picks A/B/C on the Telegram approval card.
"""
from __future__ import annotations

import asyncio
import json
from typing import List, Optional

from pydantic import BaseModel, Field

from shared.db import execute, fetch_all, fetch_one
from shared.llm import score_json
from shared.logging import get_logger

log = get_logger("bot6.approval.hooks")

POOL = ["groq", "openrouter", "gemini"]

_SYSTEM = (
    "You write hook lines for TikTok / Reels / YouTube Shorts. Each hook "
    "is the very first on-screen line of a clip and must make a viewer "
    "stop scrolling in <2 seconds. Produce exactly three variants with "
    "distinct angles: curiosity (A), shock cold-open (B), insider "
    "authority (C). Each hook: 3-9 words, no emoji, no hashtags, UPPERCASE "
    "or title case, English. Also give a tight caption <=180 chars for the "
    "post body. Return ONLY the JSON object."
)


class HookSet(BaseModel):
    hook_a: str = Field(min_length=3, max_length=90)
    hook_b: str = Field(min_length=3, max_length=90)
    hook_c: str = Field(min_length=3, max_length=90)
    caption: str = Field(min_length=10, max_length=220)


async def _generate(brand: str, transcript_snippet: str) -> Optional[HookSet]:
    user = (
        f"Brand: {brand}\n"
        f"Transcript of the clip:\n---\n{transcript_snippet.strip()}\n---\n"
        f"Write the three hook variants + caption now."
    )
    try:
        return await score_json(_SYSTEM, user, HookSet,
                                temperature=0.6, max_tokens=500, pool=POOL)
    except Exception as e:  # noqa: BLE001
        log.warning("hook gen failed: %s", e)
        return None


def generate_for_clip(clip_id: str) -> Optional[HookSet]:
    """Fill bot6_clips.hook_variants for one clip. Idempotent — returns the
    stored HookSet if already generated."""
    row = fetch_one(
        "SELECT c.id, c.hook_variants, c.title, cand.brand, cand.transcript_snippet "
        "FROM bot6_clips c "
        "LEFT JOIN bot6_candidates cand ON cand.id = c.candidate_id "
        "WHERE c.id = %s",
        (clip_id,),
    )
    if not row:
        return None
    if row["hook_variants"]:
        hv = row["hook_variants"]
        if isinstance(hv, str):
            hv = json.loads(hv)
        try:
            return HookSet(**hv)
        except Exception:  # noqa: BLE001
            pass  # regenerate on malformed JSON

    hs = asyncio.run(_generate(row["brand"] or "viral_clips",
                               row["transcript_snippet"] or row["title"] or ""))
    if not hs:
        return None
    execute(
        "UPDATE bot6_clips SET hook_variants=%s::jsonb, title=COALESCE(title, %s) "
        "WHERE id=%s",
        (hs.model_dump_json(), hs.hook_a[:120], clip_id),
    )
    return hs


def generate_batch(limit: int) -> List[str]:
    rows = fetch_all(
        "SELECT id FROM bot6_clips "
        "WHERE status='ready' AND hook_variants IS NULL "
        "ORDER BY rendered_at DESC LIMIT %s",
        (limit,),
    )
    done: list[str] = []
    for r in rows:
        if generate_for_clip(str(r["id"])):
            done.append(str(r["id"]))
    return done
