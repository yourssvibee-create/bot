"""Facebook Page poster — photo + message."""
from __future__ import annotations

import os
from typing import Any

import httpx

API = "https://graph.facebook.com/v21.0"


def _token() -> str: return os.environ["BOT10_FACEBOOK_PAGE_ACCESS_TOKEN"]
def _page() -> str: return os.environ["BOT10_FACEBOOK_PAGE_ID"]


def post_photo(image_url: str, message: str) -> dict[str, Any]:
    with httpx.Client(timeout=30.0) as c:
        r = c.post(f"{API}/{_page()}/photos",
                   params={"url": image_url, "caption": message[:600],
                           "access_token": _token()})
        r.raise_for_status()
        return r.json()
