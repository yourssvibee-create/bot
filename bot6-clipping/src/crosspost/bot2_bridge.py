"""Cross-pollination: >10k-view Bot 6 winners → @omin_vo via Bot 2.

Brief rule (locked): any Bot 6 clip crossing >10k views within 48 hours
auto cross-posts to @omin_vo main brand accounts, REFRAMED as commentary,
NEVER re-uploaded verbatim.

Example reframe:
    "Saw this GTA 6 clip trending. The streamer economy is wild right
    now. — Ominvo"

This module:
1. Reads metrics rows produced by src.metrics
2. Finds clips crossing 10k within 48h that haven't cross-posted yet
3. Builds a reframed caption (no re-upload — links to the winning post)
4. Hands off to Bot 2's content generator as a draft (not auto-publish)

Rate-limited to 1 cross-post / brand / day so @omin_vo doesn't look like
an aggregator. Idempotent via bot6_crosspost_log.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Optional

from shared.db import execute, fetch_all
from shared.logging import get_logger

from ..brands import Brand
from ..config import dry_run_enabled

log = get_logger("bot6.crosspost.bot2_bridge")

VIEWS_THRESHOLD = 10_000
WINDOW_HOURS = 48
MAX_PER_BRAND_PER_DAY = 1


@dataclass(frozen=True)
class Candidate:
    clip_id: str
    brand: Brand
    platform: str
    external_url: str
    views: int
    posted_at: datetime
    hook_title: str


_REFRAMES: dict[Brand, str] = {
    "viralclips": "Saw this {speaker_hint}clip blowing up. The podcast "
                  "attention economy keeps shifting. — Ominvo",
    "gta6vault":  "Saw this {speaker_hint}clip trending. The streamer "
                  "economy is wild right now. — Ominvo",
    "controversies": "This {speaker_hint}clip is dividing comment sections "
                     "today. Interesting signal on what the algorithm is "
                     "rewarding. — Ominvo",
}


def _speaker_hint(title: str) -> str:
    """Pull a speaker name out of the hook title if we can, else empty.
    We don't name the brand account — just the person in the clip —
    because the brand accounts stay unlinked to Ominvo (brief rule)."""
    # Titles are "Kai Cenat's First GTA 6 Shootout" etc. Front word is
    # usually the person. Keep it short to avoid misattribution.
    first = title.split(" ")[0].strip().strip("'’s,.")
    if 2 <= len(first) <= 20 and first[0].isupper():
        return f"{first} "
    return ""


def _reframe(brand: Brand, title: str) -> str:
    template = _REFRAMES[brand]
    return template.format(speaker_hint=_speaker_hint(title))


async def find_candidates() -> list[Candidate]:
    """Pull >10k-view clips posted in the last 48h with no cross-post row.

    Schema path: bot6_candidates -> bot6_clips -> bot6_posts. The viewable
    URL and view count live on bot6_posts; the hook title lives on
    bot6_clips.title. We dedupe at the candidate level so the three A/B/C
    variants of one moment produce at most one @omin_vo cross-post.
    """
    rows = await fetch_all(
        """
        SELECT DISTINCT ON (c.id)
               c.id            AS candidate_id,
               c.brand         AS brand,
               p.platform      AS platform,
               p.post_url      AS post_url,
               p.views         AS views,
               p.posted_at     AS posted_at,
               cl.title        AS hook_title
          FROM bot6_candidates c
          JOIN bot6_clips  cl ON cl.candidate_id = c.id
          JOIN bot6_posts  p  ON p.clip_id = cl.id
         WHERE p.views >= %s
           AND p.posted_at >= NOW() - (%s || ' hours')::interval
           AND NOT EXISTS (
                 SELECT 1 FROM bot6_crosspost_log x
                  WHERE x.candidate_id = c.id
               )
         ORDER BY c.id, p.views DESC
        """,
        (VIEWS_THRESHOLD, WINDOW_HOURS),
    )
    return [
        Candidate(
            clip_id=r["candidate_id"],
            brand=r["brand"],
            platform=r["platform"],
            external_url=r["post_url"] or "",
            views=r["views"] or 0,
            posted_at=r["posted_at"],
            hook_title=r["hook_title"] or "",
        )
        for r in rows
    ]


async def _daily_count(brand: Brand) -> int:
    rows = await fetch_all(
        """
        SELECT COUNT(*) AS n FROM bot6_crosspost_log
         WHERE brand = %s AND posted_at >= NOW() - interval '24 hours'
        """,
        (brand,),
    )
    return int(rows[0]["n"]) if rows else 0


async def queue_for_bot2(candidate: Candidate) -> Optional[str]:
    """Insert a draft into bot2's content queue and record the crosspost.

    Returns the inserted bot2 draft id, or None if rate-limited / dry-run.
    We insert as 'draft' status so a human reviews the reframe before
    @omin_vo publishes — same approval loop Bot 2 already runs.
    """
    if dry_run_enabled():
        log.info("crosspost_dry_run clip=%s views=%s", candidate.clip_id, candidate.views)
        return None

    if await _daily_count(candidate.brand) >= MAX_PER_BRAND_PER_DAY:
        log.info("crosspost_rate_limited brand=%s", candidate.brand)
        return None

    caption = _reframe(candidate.brand, candidate.hook_title)
    draft_rows = await fetch_all(
        """
        INSERT INTO bot2_drafts (source_bot, source_ref, caption, link_url, status)
        VALUES ('bot6', %s, %s, %s, 'draft')
        RETURNING id
        """,
        (candidate.clip_id, caption, candidate.external_url),
    )
    draft_id = str(draft_rows[0]["id"]) if draft_rows else None

    await execute(
        """
        INSERT INTO bot6_crosspost_log (candidate_id, brand, bot2_draft_id, posted_at)
        VALUES (%s, %s, %s, NOW())
        """,
        (candidate.clip_id, candidate.brand, draft_id),
    )
    log.info(
        "crosspost_queued clip=%s brand=%s bot2_draft=%s views=%s",
        candidate.clip_id, candidate.brand, draft_id, candidate.views,
    )
    return draft_id


async def run_once() -> int:
    """Poll pass — call from the orchestrator every N minutes. Returns
    number of cross-posts queued."""
    queued = 0
    for cand in await find_candidates():
        if await queue_for_bot2(cand):
            queued += 1
    return queued
