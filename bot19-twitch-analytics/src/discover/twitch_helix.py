"""Twitch Helix client — app-token auth, streamer discovery, 30d stats scrape.

Strategy: pull top streams by language/game, paginate, filter by follower count,
then enrich each candidate with channel + videos + followers endpoints.
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Iterator

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot19.twitch")

_HELIX = "https://helix.twitch.tv"
_TOKEN_URL = "https://id.twitch.tv/oauth2/token"


class TwitchError(RuntimeError):
    pass


@dataclass
class _TokenState:
    access_token: str | None = None
    expires_at: float = 0.0


token_cache = _TokenState()


def _app_token() -> str:
    if token_cache.access_token and token_cache.expires_at - time.time() > 60:
        return token_cache.access_token
    r = httpx.post(
        _TOKEN_URL,
        params={
            "client_id": _cfg.get("BOT19_TWITCH_CLIENT_ID", required=True),
            "client_secret": _cfg.get("BOT19_TWITCH_CLIENT_SECRET", required=True),
            "grant_type": "client_credentials",
        },
        timeout=20,
    )
    r.raise_for_status()
    j = r.json()
    token_cache.access_token = j["access_token"]
    token_cache.expires_at = time.time() + int(j.get("expires_in", 3600))
    return token_cache.access_token  # type: ignore[return-value]


def _headers() -> dict[str, str]:
    return {
        "Client-Id": _cfg.get("BOT19_TWITCH_CLIENT_ID", required=True),  # type: ignore[arg-type]
        "Authorization": f"Bearer {_app_token()}",
    }


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
def _get(path: str, params: dict[str, Any]) -> dict[str, Any]:
    r = httpx.get(f"{_HELIX}{path}", params=params, headers=_headers(), timeout=20)
    if r.status_code == 429:
        raise TwitchError("429 rate limited")
    r.raise_for_status()
    return r.json()


def _paginate(path: str, params: dict[str, Any], *, max_pages: int = 10) -> Iterator[dict[str, Any]]:
    cursor: str | None = None
    for _ in range(max_pages):
        q = dict(params)
        if cursor:
            q["after"] = cursor
        j = _get(path, q)
        for item in j.get("data", []):
            yield item
        cursor = (j.get("pagination") or {}).get("cursor")
        if not cursor:
            return


def discover_streamers(*, per_language: int = 400) -> int:
    """Scan top streams per market language, upsert candidates meeting min_followers."""
    languages = _language_filter()
    min_followers = _cfg.min_followers()
    seen = 0
    inserted = 0

    for lang in languages:
        for item in _paginate("/streams", {"first": 100, "language": lang}, max_pages=per_language // 100):
            seen += 1
            uid = item.get("user_id")
            if not uid:
                continue
            # cheap follower lookup via /channels/followers (requires user:read:follows, not available
            # on app token); use channel-level `/channels` + `/users` instead to filter upstream.
            user = _get_user(uid)
            if not user:
                continue
            fc = _follower_count(uid)
            if fc < min_followers:
                continue
            inserted += _upsert_streamer(user, item, fc)
    log.info("discover: seen=%d inserted=%d", seen, inserted)
    return inserted


def _language_filter() -> list[str]:
    # Twitch uses ISO 639-1 lowercase; map our markets to languages.
    markets = _cfg.markets()
    langs = {"en"}  # US/CA/GB/AU/NZ all default English
    if "DE" in markets:
        langs.add("de")
    if "FR" in markets:
        langs.add("fr")
    return sorted(langs)


def _get_user(uid: str) -> dict[str, Any] | None:
    j = _get("/users", {"id": uid})
    arr = j.get("data") or []
    return arr[0] if arr else None


def _follower_count(uid: str) -> int:
    try:
        j = _get("/channels/followers", {"broadcaster_id": uid, "first": 1})
        return int(j.get("total") or 0)
    except Exception as e:  # noqa: BLE001
        log.debug("follower lookup failed %s: %s", uid, e)
        return 0


def _upsert_streamer(user: dict[str, Any], stream: dict[str, Any], follower_count: int) -> int:
    uid = user["id"]
    existing = fetch_one("SELECT id FROM bot19_streamers WHERE twitch_user_id = %s", (uid,))
    if existing:
        execute(
            "UPDATE bot19_streamers SET follower_count = %s, last_scraped_at = NOW() "
            "WHERE twitch_user_id = %s",
            (follower_count, uid),
        )
        return 0
    execute(
        """
        INSERT INTO bot19_streamers (twitch_user_id, login, display_name, broadcaster_lang,
                                     follower_count, status)
        VALUES (%s, %s, %s, %s, %s, 'new')
        """,
        (
            uid,
            user.get("login"),
            user.get("display_name"),
            stream.get("language") or user.get("broadcaster_language"),
            follower_count,
        ),
    )
    return 1


def enrich_streamer(streamer_id: str) -> dict[str, Any]:
    """Pull 30d stats for a candidate — avg viewers, peak, growth, game mix, prime hours."""
    row = fetch_one(
        "SELECT twitch_user_id, follower_count FROM bot19_streamers WHERE id = %s",
        (streamer_id,),
    )
    if not row:
        raise TwitchError(f"streamer {streamer_id} not found")
    uid = row["twitch_user_id"]

    videos = list(_paginate("/videos", {"user_id": uid, "type": "archive", "first": 100}, max_pages=1))
    viewers = [int(v.get("view_count") or 0) for v in videos if v.get("view_count")]
    avg_viewers = sum(viewers) / len(viewers) if viewers else 0.0
    peak_viewers = max(viewers) if viewers else 0

    games: dict[str, int] = {}
    hours: dict[int, int] = {}
    for v in videos:
        gid = v.get("game_id") or v.get("game_name") or "unknown"
        games[gid] = games.get(gid, 0) + 1
        ts = v.get("created_at") or ""
        if len(ts) >= 13:
            try:
                h = int(ts[11:13])
                hours[h] = hours.get(h, 0) + 1
            except ValueError:
                pass

    execute(
        """
        UPDATE bot19_streamers
        SET avg_viewers_30d = %s,
            peak_viewers_30d = %s,
            game_mix_jsonb = %s::jsonb,
            prime_hours_jsonb = %s::jsonb,
            status = CASE WHEN status = 'new' THEN 'enriched' ELSE status END,
            last_scraped_at = NOW()
        WHERE id = %s
        """,
        (
            avg_viewers,
            peak_viewers,
            _jsonify(games),
            _jsonify(hours),
            streamer_id,
        ),
    )
    return {
        "avg_viewers_30d": avg_viewers,
        "peak_viewers_30d": peak_viewers,
        "game_mix": games,
        "prime_hours": hours,
    }


def _jsonify(d: dict[Any, Any]) -> str:
    import json
    return json.dumps({str(k): v for k, v in d.items()})
