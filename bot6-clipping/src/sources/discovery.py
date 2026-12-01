"""Layer 1 — source discovery.

For each active `bot6_sources` row, fetch newly-published content since
`last_scraped_at`. Each discovered video/stream/post becomes a candidate
window (one per source URL) in `bot6_candidates` with zero signal scores —
the signal detector in Layer 3 fills those in.

Platform fetchers:
  youtube  → YouTube Data API v3 (search.list ?channelId=... &order=date)
  twitch   → Helix /videos ?user_login=<handle> (needs client-cred token)
  reddit   → PRAW  /r/<sub>/new
  podcast  → feedparser / plain httpx on RSS
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Iterable, Optional

import httpx

from shared.config import get, is_placeholder
from shared.db import execute, fetch_all
from shared.logging import get_logger

from src import config as _cfg  # noqa: F401 — fires require_bot_id

log = get_logger("bot6.sources.discovery")


@dataclass
class Discovered:
    source_id: str
    brand: str
    url: str
    duration_sec: int = 0
    published_at: Optional[datetime] = None
    title: str = ""


# ─── YouTube ─────────────────────────────────────────────────────────────
_YT_SEARCH = "https://www.googleapis.com/youtube/v3/search"
_YT_VIDEOS = "https://www.googleapis.com/youtube/v3/videos"


def _youtube(channel_id: str, since: Optional[datetime]) -> list[dict[str, Any]]:
    key = get("BOT6_YOUTUBE_API_KEY")
    if not key or is_placeholder(key):
        log.info("youtube.no_key channel=%s", channel_id)
        return []
    params = {
        "part": "snippet", "channelId": channel_id,
        "order": "date", "type": "video", "maxResults": "15", "key": key,
    }
    if since:
        params["publishedAfter"] = since.replace(microsecond=0).isoformat().replace("+00:00", "Z")
    try:
        r = httpx.get(_YT_SEARCH, params=params, timeout=15)
        r.raise_for_status()
        items = r.json().get("items", [])
    except Exception as e:
        log.warning("youtube.search_failed channel=%s err=%s", channel_id, e)
        return []
    # Second call to pull contentDetails (duration). Batched.
    video_ids = [i["id"]["videoId"] for i in items if (i.get("id") or {}).get("videoId")]
    if not video_ids:
        return []
    try:
        d = httpx.get(_YT_VIDEOS, params={
            "part": "contentDetails,snippet", "id": ",".join(video_ids), "key": key,
        }, timeout=15)
        d.raise_for_status()
        meta = {m["id"]: m for m in d.json().get("items", [])}
    except Exception as e:
        log.warning("youtube.videos_failed err=%s", e)
        meta = {}
    out: list[dict[str, Any]] = []
    for i in items:
        vid = (i.get("id") or {}).get("videoId")
        if not vid:
            continue
        m = meta.get(vid, {})
        out.append({
            "url": f"https://www.youtube.com/watch?v={vid}",
            "title": (i.get("snippet") or {}).get("title", "")[:300],
            "published_at": (i.get("snippet") or {}).get("publishedAt"),
            "duration_iso": (m.get("contentDetails") or {}).get("duration", ""),
        })
    return out


# ─── Twitch (VOD list) ───────────────────────────────────────────────────
_TWITCH_TOKEN_URL = "https://id.twitch.tv/oauth2/token"
_TWITCH_USERS = "https://api.twitch.tv/helix/users"
_TWITCH_VIDEOS = "https://api.twitch.tv/helix/videos"
_twitch_token_cache: dict[str, Any] = {"token": None, "exp": 0}


def _twitch_token() -> Optional[str]:
    now = time.time()
    if _twitch_token_cache["token"] and _twitch_token_cache["exp"] > now + 60:
        return _twitch_token_cache["token"]
    cid = get("BOT6_TWITCH_CLIENT_ID")
    cs = get("BOT6_TWITCH_CLIENT_SECRET")
    if not cid or not cs or is_placeholder(cid) or is_placeholder(cs):
        return None
    try:
        r = httpx.post(_TWITCH_TOKEN_URL, data={
            "client_id": cid, "client_secret": cs, "grant_type": "client_credentials",
        }, timeout=15)
        r.raise_for_status()
        data = r.json()
        _twitch_token_cache["token"] = data["access_token"]
        _twitch_token_cache["exp"] = now + int(data.get("expires_in", 3600))
        return _twitch_token_cache["token"]
    except Exception as e:
        log.warning("twitch.token_failed err=%s", e)
        return None


def _twitch(user_login: str, since: Optional[datetime]) -> list[dict[str, Any]]:
    tok = _twitch_token()
    cid = get("BOT6_TWITCH_CLIENT_ID")
    if not tok or not cid:
        log.info("twitch.no_cred user=%s", user_login)
        return []
    h = {"Authorization": f"Bearer {tok}", "Client-Id": cid}
    try:
        u = httpx.get(_TWITCH_USERS, params={"login": user_login}, headers=h, timeout=15)
        u.raise_for_status()
        users = u.json().get("data", [])
        if not users:
            return []
        uid = users[0]["id"]
        v = httpx.get(_TWITCH_VIDEOS, params={"user_id": uid, "first": "15", "type": "archive"}, headers=h, timeout=15)
        v.raise_for_status()
        vids = v.json().get("data", [])
    except Exception as e:
        log.warning("twitch.fetch_failed user=%s err=%s", user_login, e)
        return []
    out = []
    for v in vids:
        pub = v.get("published_at") or v.get("created_at")
        if since and pub and pub < since.replace(microsecond=0).isoformat().replace("+00:00", "Z"):
            continue
        out.append({"url": v.get("url"), "title": (v.get("title") or "")[:300],
                    "published_at": pub, "duration_iso": v.get("duration", "")})
    return out


# ─── Reddit ──────────────────────────────────────────────────────────────
def _reddit(subreddit: str, since: Optional[datetime]) -> list[dict[str, Any]]:
    try:
        import praw  # type: ignore
    except ImportError:
        log.info("reddit.praw_missing")
        return []
    cid = get("BOT6_REDDIT_SCRIPT_CLIENT_ID") or get("BOT14_REDDIT_SCRIPT_CLIENT_ID")
    secret = get("BOT6_REDDIT_SCRIPT_SECRET") or get("BOT14_REDDIT_SCRIPT_SECRET")
    ua = get("BOT6_REDDIT_USER_AGENT") or get("BOT14_REDDIT_USER_AGENT") or "bot6-clipping/0.1"
    if not cid or not secret or is_placeholder(cid) or is_placeholder(secret):
        log.info("reddit.no_cred sub=%s", subreddit)
        return []
    try:
        r = praw.Reddit(client_id=cid, client_secret=secret, user_agent=ua, read_only=True)
        out = []
        for p in r.subreddit(subreddit).new(limit=25):
            if since and datetime.fromtimestamp(p.created_utc, tz=timezone.utc) <= since:
                continue
            # Only keep video-bearing posts (link to YT/Twitch/Streamable or Reddit video).
            url = str(p.url or "")
            if not any(h in url for h in ("youtube.com", "youtu.be", "twitch.tv", "streamable.com", "v.redd.it", "clips.twitch.tv")):
                continue
            out.append({"url": url, "title": (p.title or "")[:300],
                        "published_at": datetime.fromtimestamp(p.created_utc, tz=timezone.utc).isoformat(),
                        "duration_iso": ""})
        return out
    except Exception as e:
        log.warning("reddit.fetch_failed sub=%s err=%s", subreddit, e)
        return []


# ─── Podcast RSS ─────────────────────────────────────────────────────────
def _podcast(rss_url: str, since: Optional[datetime]) -> list[dict[str, Any]]:
    import re
    try:
        r = httpx.get(rss_url, timeout=20)
        r.raise_for_status()
        xml = r.text
    except Exception as e:
        log.warning("podcast.rss_failed url=%s err=%s", rss_url, e)
        return []
    out = []
    items = re.findall(r"<item>(.*?)</item>", xml, flags=re.S)[:15]
    for it in items:
        enc = re.search(r'<enclosure[^>]+url="([^"]+)"', it)
        title = re.search(r"<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>", it, flags=re.S)
        pub = re.search(r"<pubDate>(.*?)</pubDate>", it)
        if not enc:
            continue
        out.append({"url": enc.group(1), "title": (title.group(1).strip() if title else "")[:300],
                    "published_at": pub.group(1) if pub else None, "duration_iso": ""})
    return out


# ─── ISO8601 duration → seconds (for YouTube PT1H2M3S) ───────────────────
def _iso_to_seconds(iso: str) -> int:
    import re
    if not iso:
        return 0
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso)
    if not m:
        # Twitch returns "1h30m12s"
        m2 = re.match(r"(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?", iso)
        if m2:
            h, mi, s = (int(x) if x else 0 for x in m2.groups())
            return h * 3600 + mi * 60 + s
        return 0
    h, mi, s = (int(x) if x else 0 for x in m.groups())
    return h * 3600 + mi * 60 + s


# ─── Public entrypoint ───────────────────────────────────────────────────
_PLATFORM_FETCHERS = {
    "youtube": _youtube,
    "twitch":  _twitch,
    "reddit":  _reddit,
    "podcast": _podcast,
}


def discover_all() -> int:
    """Scan every active source. For each new item, insert a bot6_candidates
    row (one per source URL) with zero signal scores. Returns #inserted.
    """
    sources = fetch_all(
        "SELECT id, brand, platform, source_handle, last_scraped_at FROM bot6_sources "
        "WHERE active=TRUE ORDER BY priority ASC"
    )
    inserted = 0
    for s in sources:
        fetcher = _PLATFORM_FETCHERS.get(s["platform"])
        if not fetcher:
            continue
        since = s.get("last_scraped_at")
        try:
            items = fetcher(s["source_handle"], since)
        except Exception as e:
            log.warning("discovery.exc source=%s err=%s", s["source_handle"], e)
            items = []
        for it in items:
            dur = _iso_to_seconds(str(it.get("duration_iso") or ""))
            try:
                execute(
                    "INSERT INTO bot6_candidates (source_id, brand, source_url, "
                    "window_start_sec, window_end_sec, status, transcript_snippet) "
                    "VALUES (%s, %s, %s, 0, %s, 'scored', %s)",
                    (s["id"], s["brand"], it["url"], dur, (it.get("title") or "")[:500]),
                )
                inserted += 1
            except Exception as e:
                # Likely duplicate (same source_url rediscovered); non-fatal.
                log.debug("candidate.insert_skip url=%s err=%s", it.get("url"), e)
        try:
            execute("UPDATE bot6_sources SET last_scraped_at=NOW(), "
                    "last_new_content_at=CASE WHEN %s>0 THEN NOW() ELSE last_new_content_at END "
                    "WHERE id=%s", (len(items), s["id"]))
        except Exception as e:
            log.warning("source.touch_failed id=%s err=%s", s["id"], e)
    log.info("discovery.done sources=%d new_candidates=%d", len(sources), inserted)
    return inserted


def seed_sources_if_empty() -> int:
    """Insert bot6_sources rows from seed.SEEDS if the table is empty.
    Idempotent: later edits in the DB are preserved; seeding only fires once.
    """
    from src.sources.seed import SEEDS
    existing = fetch_all("SELECT COUNT(*) AS n FROM bot6_sources")
    if existing and existing[0]["n"] > 0:
        return 0
    n = 0
    for s in SEEDS:
        try:
            execute(
                "INSERT INTO bot6_sources (brand, platform, source_handle, display_name, "
                "country_code, priority) VALUES (%s, %s, %s, %s, %s, %s)",
                (s.brand, s.platform, s.handle, s.display_name, s.country_code, s.priority),
            )
            n += 1
        except Exception as e:
            log.warning("seed.insert_skip handle=%s err=%s", s.handle, e)
    log.info("sources.seeded count=%d", n)
    return n
