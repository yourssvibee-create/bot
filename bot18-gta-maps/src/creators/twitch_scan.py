"""Twitch Helix — find GTA 5 streamers by game_id."""
from __future__ import annotations

import time
from typing import Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot18.creators.twitch")

_HELIX = "https://helix.twitch.tv"
_TOKEN_URL = "https://id.twitch.tv/oauth2/token"
_GTA_V_GAME_ID = "32982"  # Grand Theft Auto V

_token: dict[str, Any] = {"value": None, "expires_at": 0.0}


def _app_token() -> str:
    if _token["value"] and _token["expires_at"] - time.time() > 60:
        return _token["value"]
    r = httpx.post(
        _TOKEN_URL,
        params={
            "client_id": _cfg.get("BOT18_TWITCH_CLIENT_ID", required=True),
            "client_secret": _cfg.get("BOT18_TWITCH_CLIENT_SECRET", required=True),
            "grant_type": "client_credentials",
        },
        timeout=20,
    )
    r.raise_for_status()
    j = r.json()
    _token["value"] = j["access_token"]
    _token["expires_at"] = time.time() + int(j.get("expires_in", 3600))
    return _token["value"]


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
def _get(path: str, params: dict) -> dict:
    r = httpx.get(
        f"{_HELIX}{path}",
        params=params,
        headers={
            "Client-Id": _cfg.get("BOT18_TWITCH_CLIENT_ID", required=True),
            "Authorization": f"Bearer {_app_token()}",
        },
        timeout=20,
    )
    r.raise_for_status()
    return r.json()


def scan_twitch(*, max_pages: int = 5) -> int:
    if not _cfg.has_twitch_api():
        return 0
    added = 0
    cursor: str | None = None
    for _ in range(max_pages):
        params = {"game_id": _GTA_V_GAME_ID, "first": 100}
        if cursor:
            params["after"] = cursor
        j = _get("/streams", params)
        for s in j.get("data", []):
            user = _get("/users", {"id": s["user_id"]}).get("data") or [{}]
            if _upsert(user[0], s):
                added += 1
        cursor = (j.get("pagination") or {}).get("cursor")
        if not cursor:
            break
    return added


def _upsert(user: dict, stream: dict) -> int:
    uid = user.get("id") or stream.get("user_id")
    if not uid:
        return 0
    existing = fetch_one(
        "SELECT id FROM bot18_creators WHERE platform = 'twitch' AND external_id = %s", (uid,)
    )
    if existing:
        return 0
    execute(
        """
        INSERT INTO bot18_creators (platform, external_id, handle, display_name, followers,
                                    gta_relevance, status)
        VALUES ('twitch', %s, %s, %s, %s, 0.9, 'new')
        """,
        (uid, user.get("login") or stream.get("user_login"), user.get("display_name"),
         int(stream.get("viewer_count") or 0)),
    )
    return 1
