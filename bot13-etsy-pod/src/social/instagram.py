"""Instagram Graph API — business account container → publish flow."""
from __future__ import annotations

import os
from typing import Any

import httpx
from tenacity import stop_after_attempt, retry, wait_exponential

API = "https://graph.facebook.com/v21.0"


def _token() -> str: return os.environ["BOT13_INSTAGRAM_ACCESS_TOKEN"]
def _acct() -> str: return os.environ["BOT13_INSTAGRAM_ACCOUNT_ID"]


@retry(stop=stop_after_attempt(3), wait=wait_exponential(2, 4, 30))
def post_carousel(image_urls: list[str], caption: str) -> dict[str, Any]:
    with httpx.Client(timeout=60.0) as c:
        children: list[str] = []
        for url in image_urls[:10]:
            r = c.post(f"{API}/{_acct()}/media",
                       params={"image_url": url, "is_carousel_item": "true",
                               "access_token": _token()})
            r.raise_for_status()
            children.append(r.json()["id"])
        r = c.post(f"{API}/{_acct()}/media",
                   params={"media_type": "CAROUSEL",
                           "children": ",".join(children),
                           "caption": caption[:2200],
                           "access_token": _token()})
        r.raise_for_status()
        container = r.json()["id"]
        r = c.post(f"{API}/{_acct()}/media_publish",
                   params={"creation_id": container, "access_token": _token()})
        r.raise_for_status()
        return r.json()
