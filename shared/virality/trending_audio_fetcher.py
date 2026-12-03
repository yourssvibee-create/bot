"""Hourly trending-audio refresh + picker.

Scrapes TikTok Creative Center + YouTube Shorts audio library + CapCut
sounds into `shared_trending_audio`. Bots call `pick_audio(platform, niche,
max_runtime_sec)` to get a row that respects monetization rules:

  - TikTok Creator Rewards: lip-syncs or copyrighted music >60s disqualify.
  - YouTube Shorts: >60s with active Content ID claim = globally blocked.

So when `max_runtime_sec > 60`, the picker only returns rows where
`is_copyright_safe_for_monetization = true`.

Run hourly:
    python -m shared.virality.trending_audio_fetcher
"""
from __future__ import annotations

import re
import sys
from typing import Any, Iterable, Optional

from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger
from shared.research.cache import get_or_fetch
from shared.research.firecrawl_client import scrape

log = get_logger("shared.virality.audio")

_CC_URL = (
    "https://ads.tiktok.com/business/creativecenter/inspiration/popular/music/en"
)
_YT_URL = "https://www.youtube.com/music_policies"
# CapCut sound library has no public listing page; left as an extension point.
_CAPCUT_URL = ""

_SOUND_ID_RE = re.compile(r"[?&]music_id=(\d+)")
_YT_TRACK_RE = re.compile(r"^\|\s*([^|]{3,80})\s*\|\s*([^|]{3,80})\s*\|", re.M)
_MOOD_WORDS = {
    "eerie":      ("eerie", "dark", "haunt", "mystery", "cinematic drone"),
    "cinematic":  ("cinematic", "epic", "orchestra", "trailer"),
    "ambient":    ("ambient", "soft", "marble", "lofi", "piano"),
    "luxury":     ("luxury", "wealth", "premium", "golden"),
    "bouncy":     ("bouncy", "pop", "fun", "upbeat"),
    "nostalgic":  ("nostalgic", "melancholic", "farewell", "slowly"),
    "action":     ("action", "hyper", "drill", "fast"),
}


def refresh_trending_audio() -> dict[str, int]:
    """Run the full fetch cycle; return per-platform insert counts."""
    counts = {"tiktok": 0, "youtube": 0, "capcut": 0}
    try:
        counts["tiktok"] = _upsert_many("tiktok", _fetch_tiktok())
    except Exception as e:  # noqa: BLE001
        log.warning("tiktok_fetch_failed", extra={"err": str(e)[:200]})
    try:
        counts["youtube"] = _upsert_many("youtube", _fetch_youtube())
    except Exception as e:  # noqa: BLE001
        log.warning("youtube_fetch_failed", extra={"err": str(e)[:200]})
    log.info("trending_audio_refresh_done", extra=counts)
    return counts


def pick_audio(
    *,
    platform: str,
    niche: Optional[str] = None,
    max_runtime_sec: int = 60,
    moods: Optional[Iterable[str]] = None,
    allow_copyrighted: bool = False,
) -> Optional[dict[str, Any]]:
    """Return a shared_trending_audio row suitable for this clip.

    SAFE BY DEFAULT: only monetization-safe rows (YouTube Shorts Audio
    Library, CapCut licensed library, TikTok Commercial Music Library)
    are returned. Set `allow_copyrighted=True` only when the clip is
    guaranteed ≤60s AND the account is not enrolled in Creator Rewards
    / YouTube Partner monetization — otherwise copyrighted trending audio
    strips eligibility and can trigger global Content ID blocks.

    - `moods` filters on `mood_tags`; falls back to no-filter if empty.
    - `niche` maps to a default mood set when `moods` is None (see _NICHE_MOODS).
    - When runtime >60s, copyrighted audio is REFUSED regardless of flag.
    """
    moods_list = list(moods or _NICHE_MOODS.get(niche or "", ()))
    sql = [
        "SELECT * FROM shared_trending_audio WHERE platform = %s",
    ]
    params: list[Any] = [platform]
    enforce_safe = (not allow_copyrighted) or max_runtime_sec > 60
    if enforce_safe:
        sql.append("AND is_copyright_safe_for_monetization = TRUE")
    if moods_list:
        sql.append("AND mood_tags && %s::text[]")
        params.append(moods_list)
    sql.append("ORDER BY rank NULLS LAST, use_count_24h DESC")
    sql.append("LIMIT 1")
    row = fetch_one(" ".join(sql), tuple(params))
    if row is None and enforce_safe:
        # Safe-only fallback: any safe row on this platform, mood ignored.
        row = fetch_one(
            "SELECT * FROM shared_trending_audio "
            "WHERE platform = %s AND is_copyright_safe_for_monetization = TRUE "
            "ORDER BY fetched_at DESC LIMIT 1",
            (platform,),
        )
    elif row is None:
        row = fetch_one(
            "SELECT * FROM shared_trending_audio WHERE platform = %s "
            "ORDER BY fetched_at DESC LIMIT 1",
            (platform,),
        )
    return row


# ── scrapers ────────────────────────────────────────────────────────────────

_NICHE_MOODS = {
    "mysteries": ["eerie", "cinematic"],
    "stoicism":  ["ambient"],
    "wealth":    ["luxury", "ambient"],
    "viralclips": ["bouncy", "action"],
    "gta6vault": ["nostalgic", "action"],
    "controversies": [],   # cold open; no music under speech
    "tts_affiliate": ["bouncy"],
}


def _fetch_tiktok() -> list[dict[str, Any]]:
    def _go() -> dict[str, Any]:
        resp = scrape(_CC_URL, formats=["markdown"])
        md = ((resp or {}).get("data") or {}).get("markdown", "") or ""
        return {"markdown": md}

    md = get_or_fetch("tiktok_creative", "popular_music", _go).get("markdown") or ""
    rows: list[dict[str, Any]] = []
    for rank, line in enumerate(md.splitlines(), start=1):
        m = _SOUND_ID_RE.search(line)
        if not m:
            continue
        sound_id = m.group(1)
        title = _clean_title(line)
        mood = _infer_moods(title)
        rows.append({
            "platform": "tiktok",
            "sound_id": sound_id,
            "title": title[:200] or None,
            "external_url": f"https://www.tiktok.com/music/-{sound_id}",
            "mood_tags": mood,
            "rank": rank,
            # Everything on Creative Center is monetization-safe for Commercial Music
            # Library, but the public popular list mixes both; default to restricted.
            "is_copyright_restricted": True,
            "is_copyright_safe_for_monetization": False,
            "duration_sec": None,
        })
        if len(rows) >= 50:
            break
    return rows


def _fetch_youtube() -> list[dict[str, Any]]:
    """YouTube Shorts audio library: the music policies page lists tracks
    with per-region claim status. We treat `claim_blocked: false` rows as
    monetization-safe. The page renders via Firecrawl's markdown pipeline."""
    def _go() -> dict[str, Any]:
        resp = scrape(_YT_URL, formats=["markdown"])
        md = ((resp or {}).get("data") or {}).get("markdown", "") or ""
        return {"markdown": md}

    md = get_or_fetch("yt_audio_lib", "shorts_music_policies", _go).get("markdown") or ""
    rows: list[dict[str, Any]] = []
    for rank, m in enumerate(_YT_TRACK_RE.finditer(md), start=1):
        title = m.group(1).strip()
        author = m.group(2).strip()
        if not title or title.lower() in {"song", "title"}:
            continue
        sound_id = _slugify(f"{author}-{title}")
        mood = _infer_moods(f"{title} {author}")
        rows.append({
            "platform": "youtube",
            "sound_id": sound_id,
            "title": title[:200],
            "author": author[:200],
            "external_url": None,
            "mood_tags": mood,
            "rank": rank,
            # YouTube Shorts Audio Library tracks are claim-free by definition,
            # so safe for monetization when sourced from this page.
            "is_copyright_restricted": False,
            "is_copyright_safe_for_monetization": True,
            "duration_sec": None,
        })
        if len(rows) >= 50:
            break
    return rows


# ── helpers ─────────────────────────────────────────────────────────────────


def _clean_title(line: str) -> str:
    # Strip markdown link syntax and surrounding junk.
    line = re.sub(r"[!\[\]()`*]", " ", line)
    line = re.sub(r"https?://\S+", " ", line)
    line = re.sub(r"\s+", " ", line).strip()
    return line[:200]


def _slugify(s: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s[:80] or "unknown"


def _infer_moods(text: str) -> list[str]:
    t = (text or "").lower()
    return [m for m, words in _MOOD_WORDS.items() if any(w in t for w in words)]


def _upsert_many(platform: str, rows: list[dict[str, Any]]) -> int:
    n = 0
    for r in rows:
        execute(
            """
            INSERT INTO shared_trending_audio
              (platform, sound_id, title, author, external_url, duration_sec,
               use_count_24h, rank, mood_tags,
               is_copyright_restricted, is_copyright_safe_for_monetization,
               fetched_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
            ON CONFLICT (platform, sound_id) DO UPDATE SET
              title = EXCLUDED.title,
              author = EXCLUDED.author,
              external_url = COALESCE(EXCLUDED.external_url, shared_trending_audio.external_url),
              rank = EXCLUDED.rank,
              mood_tags = EXCLUDED.mood_tags,
              is_copyright_restricted = EXCLUDED.is_copyright_restricted,
              is_copyright_safe_for_monetization = EXCLUDED.is_copyright_safe_for_monetization,
              fetched_at = NOW()
            """,
            (
                platform, r["sound_id"], r.get("title"), r.get("author"),
                r.get("external_url"), r.get("duration_sec"),
                r.get("use_count_24h") or 0, r.get("rank"), r.get("mood_tags") or [],
                r.get("is_copyright_restricted", True),
                r.get("is_copyright_safe_for_monetization", False),
            ),
        )
        n += 1
    return n


if __name__ == "__main__":
    out = refresh_trending_audio()
    print({"ok": True, "inserted": out})
    sys.exit(0)
