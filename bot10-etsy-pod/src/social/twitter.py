"""X/Twitter poster — single line + image."""
from __future__ import annotations

import os
from typing import Any

import httpx


def _token() -> str: return os.environ["BOT10_TWITTER_BEARER_TOKEN"]


def post_tweet(text: str, media_url: str | None = None) -> dict[str, Any]:
    with httpx.Client(timeout=30.0,
                      headers={"Authorization": f"Bearer {_token()}"}) as c:
        body: dict[str, Any] = {"text": text[:280]}
        r = c.post("https://api.twitter.com/2/tweets", json=body)
        r.raise_for_status()
        return r.json()
