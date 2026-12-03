"""YouTube Data API — find GTA 5 creators by search + channel stats."""
from __future__ import annotations

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot18.creators.youtube")

_API = "https://www.googleapis.com/youtube/v3"


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
def _get(path: str, params: dict) -> dict:
    key = _cfg.get("BOT18_YT_API_KEY", required=True)
    r = httpx.get(f"{_API}{path}", params={**params, "key": key}, timeout=20)
    r.raise_for_status()
    return r.json()


def scan_youtube(*, query: str = "gta 5 custom race", pages: int = 3) -> int:
    if not _cfg.has_youtube_api():
        log.info("youtube api key missing")
        return 0
    added = 0
    page_token = None
    for _ in range(pages):
        params = {"part": "snippet", "q": query, "type": "video", "maxResults": 50}
        if page_token:
            params["pageToken"] = page_token
        j = _get("/search", params)
        channel_ids = {it["snippet"]["channelId"] for it in j.get("items", [])}
        page_token = j.get("nextPageToken")
        if not channel_ids:
            break
        stats = _get("/channels", {"part": "snippet,statistics", "id": ",".join(channel_ids)})
        for ch in stats.get("items", []):
            if _upsert(ch):
                added += 1
        if not page_token:
            break
    return added


def _upsert(channel: dict) -> int:
    cid = channel["id"]
    existing = fetch_one(
        "SELECT id FROM bot18_creators WHERE platform = 'youtube' AND external_id = %s",
        (cid,),
    )
    if existing:
        return 0
    stats = channel.get("statistics") or {}
    snippet = channel.get("snippet") or {}
    execute(
        """
        INSERT INTO bot18_creators (platform, external_id, handle, display_name, followers,
                                    gta_relevance, status)
        VALUES ('youtube', %s, %s, %s, %s, %s, 'new')
        """,
        (
            cid,
            (snippet.get("customUrl") or snippet.get("title") or cid)[:80],
            snippet.get("title"),
            int(stats.get("subscriberCount") or 0),
            0.8,  # seeded; later a Groq judge pass refines
        ),
    )
    return 1
