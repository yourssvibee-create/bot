"""Pinterest pin creator. Uses Pinterest API v5.
Boards are mapped per niche via BOT10_PINTEREST_BOARD_MAP (JSON).
"""
from __future__ import annotations

import json
import os
from typing import Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from shared.logging import get_logger

log = get_logger("bot10.social.pinterest")

API = "https://api.pinterest.com/v5"


def _token() -> str:
    return os.environ["BOT10_PINTEREST_ACCESS_TOKEN"]


def _board_for(niche_slug: str) -> str | None:
    raw = os.environ.get("BOT10_PINTEREST_BOARD_MAP", "{}")
    try:
        return json.loads(raw).get(niche_slug)
    except Exception:
        return None


@retry(stop=stop_after_attempt(3), wait=wait_exponential(2, 4, 30))
def create_pin(*, niche_slug: str, title: str, description: str,
               image_url: str, link: str) -> dict[str, Any]:
    board = _board_for(niche_slug)
    if not board:
        raise RuntimeError(f"no pinterest board mapped for niche {niche_slug}")
    with httpx.Client(timeout=30.0, headers={"Authorization": f"Bearer {_token()}"}) as c:
        r = c.post(f"{API}/pins", json={
            "board_id": board,
            "title": title[:100],
            "description": description[:800],
            "link": link,
            "media_source": {"source_type": "image_url", "url": image_url},
        })
        r.raise_for_status()
        return r.json()
