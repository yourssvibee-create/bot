"""Pinterest poster: primary = Pinterest API v5, secondary = direct HTTP,
tertiary = Playwright."""
from __future__ import annotations

from typing import Any
from uuid import UUID

import httpx

from shared.config import get, is_placeholder
from shared.logging import get_logger

from ._base import PostResult, run_fallback

log = get_logger("bot14.dist.pinterest")

PIN_URL = "https://api.pinterest.com/v5/pins"


def _primary(ctx: dict[str, Any]) -> dict[str, Any]:
    token = get("BOT14_PINTEREST_APP_TOKEN")
    if not token or is_placeholder(token):
        return {"ok": False, "error": "pinterest token not set"}
    if not ctx["media"]:
        return {"ok": False, "error": "pinterest requires an image"}
    try:
        r = httpx.post(
            PIN_URL,
            headers={"Authorization": f"Bearer {token}"},
            json={
                "title": ctx["content"][:100],
                "description": ctx["content"][:500],
                "media_source": {"source_type": "image_url", "url": ctx["media"][0]},
            },
            timeout=30,
        )
        r.raise_for_status()
        data = r.json()
        pid = data.get("id")
        return {"ok": True, "url": f"https://www.pinterest.com/pin/{pid}", "raw": data}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def _secondary(ctx: dict[str, Any]) -> dict[str, Any]:
    # Direct HTTP against undocumented Pinterest internal endpoints.
    return {"ok": False, "error": "pinterest direct-HTTP pending wire-up"}


def _tertiary(ctx: dict[str, Any]) -> dict[str, Any]:
    return {"ok": False, "error": "pinterest playwright pending wire-up"}


def post(account_id: UUID | str, content: str, media: list[str], *, gig_id=None) -> PostResult:
    return run_fallback(
        platform="pinterest", account_id=account_id, content=content, media=media,
        chain=[("primary", _primary), ("secondary", _secondary), ("tertiary", _tertiary)],
        gig_id=gig_id,
    )
