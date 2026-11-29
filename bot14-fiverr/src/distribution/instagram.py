"""Instagram poster: primary = instagrapi, secondary = aiograpi (async),
tertiary = Playwright mobile emulation."""
from __future__ import annotations

from typing import Any
from uuid import UUID

from shared.logging import get_logger
from shared.resilience import session_store

from ._base import PostResult, run_fallback

log = get_logger("bot14.dist.instagram")


def _primary(ctx: dict[str, Any]) -> dict[str, Any]:
    try:
        from instagrapi import Client  # type: ignore
    except ImportError:
        return {"ok": False, "error": "instagrapi not installed"}
    user = ctx["account"]["username"]
    dp = ctx["device_profile"] or {}
    try:
        cl = Client()
        if dp.get("user_agent"):
            cl.set_user_agent(dp["user_agent"])
        if dp.get("locale"):
            cl.set_locale(dp["locale"])
        cookies = session_store.load(str(ctx["account"]["id"])) or {}
        if cookies:
            cl.set_settings(cookies)
        if not ctx["media"]:
            return {"ok": False, "error": "instagram requires an image"}
        media = cl.photo_upload(ctx["media"][0], caption=ctx["content"][:2200])
        return {"ok": True, "url": f"https://www.instagram.com/p/{media.code}", "raw": media.pk}
    except Exception as e:
        return {"ok": False, "error": f"{type(e).__name__}: {e}"}


def _secondary(ctx: dict[str, Any]) -> dict[str, Any]:
    try:
        import aiograpi  # type: ignore  # noqa: F401
    except ImportError:
        return {"ok": False, "error": "aiograpi not installed"}
    return {"ok": False, "error": "aiograpi secondary pending wire-up"}


def _tertiary(ctx: dict[str, Any]) -> dict[str, Any]:
    return {"ok": False, "error": "instagram playwright-mobile pending wire-up"}


def post(account_id: UUID | str, content: str, media: list[str], *, gig_id=None) -> PostResult:
    return run_fallback(
        platform="instagram", account_id=account_id, content=content, media=media,
        chain=[("primary", _primary), ("secondary", _secondary), ("tertiary", _tertiary)],
        gig_id=gig_id,
    )
