"""Personalization gate — brief rule, hard-reject when no content fits.

From the voice pack:
    "Groq must name ONE specific content reference from last 30 days.
     If it can't find one, the DM is rejected before send — no generic
     'saw your content' fallbacks ever.
     Hard rule: never reference a post older than 30 days."

This module is called BEFORE `dm_templates.render`. It returns either a
PersonalizationHit (content_ref string ready to drop into the template)
or SKIP (caller drops the outreach). The old `dm_personalizer.py` still
exists for callers that haven't migrated; new dispatcher paths go
through here.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field

from shared.llm import score_json
from shared.logging import get_logger

log = get_logger("bot8.outreach.personalizer")

MAX_POST_AGE_DAYS = 30
_POOL = ["groq", "gemini", "openrouter"]


SKIP = "__SKIP__"


@dataclass(frozen=True)
class PersonalizationHit:
    content_ref: str              # ready to interpolate into {content_ref}
    source_post_url: str
    source_posted_at: datetime


class _LLMPick(BaseModel):
    """Structured output from Groq: which post to reference and how."""
    chosen_post_index: int = Field(..., ge=-1)
    content_ref: str = Field(default="", max_length=140)
    reason: str = Field(default="")


_SYSTEM = """You are preparing a cold DM for an affiliate recruitment pitch.

Pick ONE post from the list below that is specific enough to reference
by name in an opener. The reference you generate will be dropped into
the sentence: "saw your <content_ref>".

Rules:
- Must be concrete. "your post" / "your content" / "your videos" fail.
- Good: "thread on local SEO myths last week", "reel on dentist review
  response times", "video breaking down the GMB update".
- Bad: "recent post", "last tweet", "your work".
- If NO post is specific enough — or every post is older than 30 days —
  return chosen_post_index = -1 and leave content_ref empty.
- Never invent a topic. If the post doesn't clearly state one, skip it.
- No greetings, no emojis, no first-person. Just the reference phrase.
"""


def _summarize_posts(posts: list[dict[str, Any]]) -> str:
    lines: list[str] = []
    for i, p in enumerate(posts):
        text = (p.get("text") or "")[:220].replace("\n", " ")
        age = p.get("age_days", "?")
        lines.append(f"[{i}] ({age}d ago) {text}")
    return "\n".join(lines) or "(no posts)"


async def pick(
    *,
    handle: str,
    posts: list[dict[str, Any]],
    now: Optional[datetime] = None,
) -> PersonalizationHit | Literal["__SKIP__"]:
    """`posts` is a list of recent post dicts with keys:
        text         (str, required)
        url          (str, required)
        posted_at    (datetime, timezone-aware, required)
    Returns a hit or the SKIP sentinel.
    """
    now = now or datetime.now(timezone.utc)
    cutoff = now - timedelta(days=MAX_POST_AGE_DAYS)

    # Pre-filter: >30d posts can't be referenced regardless of LLM output.
    fresh: list[dict[str, Any]] = []
    for p in posts:
        pa = p.get("posted_at")
        if not isinstance(pa, datetime) or pa < cutoff:
            continue
        fresh.append({**p, "age_days": (now - pa).days})

    if not fresh:
        log.info("personalizer_skip reason=no_posts_within_30d handle=%s", handle)
        return SKIP

    try:
        pick: _LLMPick = await score_json(
            system=_SYSTEM,
            user=f"Handle: @{handle}\nRecent posts:\n{_summarize_posts(fresh)}",
            schema=_LLMPick,
            pool=_POOL,
        )
    except Exception as e:  # noqa: BLE001
        log.warning("personalizer_llm_failed handle=%s err=%s", handle, e)
        return SKIP

    if pick.chosen_post_index < 0 or not pick.content_ref.strip():
        log.info("personalizer_skip reason=no_specific_ref handle=%s", handle)
        return SKIP

    if pick.chosen_post_index >= len(fresh):
        log.warning("personalizer_skip reason=bad_index handle=%s idx=%s", handle, pick.chosen_post_index)
        return SKIP

    chosen = fresh[pick.chosen_post_index]
    ref = pick.content_ref.strip()

    # Belt-and-braces: reject if the LLM returned a generic phrase.
    if _is_generic(ref):
        log.info("personalizer_skip reason=generic_ref ref=%r handle=%s", ref, handle)
        return SKIP

    return PersonalizationHit(
        content_ref=ref,
        source_post_url=chosen["url"],
        source_posted_at=chosen["posted_at"],
    )


_GENERIC_TOKENS = (
    "your post", "your content", "your video", "your tweet",
    "your work", "recent post", "last tweet", "your thread",
    "your reel",
)


def _is_generic(ref: str) -> bool:
    lo = ref.lower().strip()
    # Must contain a noun that's more specific than these alone.
    for t in _GENERIC_TOKENS:
        if lo == t or lo.startswith(t + " ") or lo.endswith(" " + t):
            return True
    # Must be at least 4 words, otherwise "your tweet" slips past.
    return len(lo.split()) < 4
