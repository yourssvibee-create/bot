"""Mobile Playwright wrappers for TikTok + IG Reels + FB Reels cross-posting.

These wrap `shared.playwright_base` with mobile viewport + session cookies
loaded from `bot5_accounts.session_data_encrypted` (same encryption key
as bot11). All uploads short-circuit when BOT5_POSTING_LIVE=false.
"""
from __future__ import annotations

from pathlib import Path

from shared.logging import get_logger
from shared.resilience import (
    proxy_pool,
    rate_limiter,
    session_store,  # noqa: F401 — live path uses it at Dec 20 cutover
    error_classifier,  # noqa: F401
)
from src import config as _cfg

log = get_logger("bot5.publish.mobile")

MOBILE_VIEWPORT = {"width": 390, "height": 844}
MOBILE_UA = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/17.4 Mobile/15E148 Safari/604.1"
)


class RateLimitExceeded(RuntimeError):
    pass


def _gate_before_upload(account_id: str, platform: str) -> str | None:
    """Rate + proxy pre-check. Returns assigned proxy URL (may be None)."""
    ok, remaining = rate_limiter.can_post(account_id, platform)
    if not ok:
        raise RateLimitExceeded(f"{platform} daily cap hit for {account_id}; remaining={remaining}")
    return proxy_pool.get_proxy(assigned_to=account_id)


def tiktok_upload(video: Path, caption: str, session_blob: str | None, *, account_id: str | None = None) -> str:
    """Returns the posted URL or 'DRY_RUN'. Live path lights up at Dec 20 cutover."""
    if not _cfg.posting_live_enabled():
        log.info("[DRY] tiktok upload %s caption=%r", video, caption[:80])
        return "DRY_RUN"
    proxy = _gate_before_upload(account_id, "tiktok") if account_id else None
    # Live path (Dec 20):
    #   from shared.playwright_base import launch_mobile
    #   session_blob = session_store.load(account_id, key=_cfg.get("BOT5_SESSION_ENC_KEY"))
    #   with launch_mobile(MOBILE_VIEWPORT, MOBILE_UA, session_blob=session_blob, proxy=proxy) as page:
    #       page.goto("https://www.tiktok.com/tiktokstudio/upload")
    #       page.set_input_files(...); page.fill('[data-e2e="video_caption"]', caption)
    #       page.click('button[data-e2e="post_btn"]')
    #       url = _wait_for_post_url(page)
    #       session_store.save(account_id, page.context.storage_state(), key=...)
    #       rate_limiter.record_post(account_id)
    #       return url
    _ = (proxy,)  # silence unused until cutover
    raise NotImplementedError("tiktok live path wired at Dec 20 cutover")


def ig_reels_upload(video: Path, caption: str, session_blob: str | None, *, account_id: str | None = None) -> str:
    if not _cfg.posting_live_enabled():
        log.info("[DRY] ig reels upload %s caption=%r", video, caption[:80])
        return "DRY_RUN"
    proxy = _gate_before_upload(account_id, "instagram") if account_id else None
    _ = (proxy,)
    raise NotImplementedError("ig reels live path wired at Dec 20 cutover")


def fb_reels_upload(video: Path, caption: str, session_blob: str | None, *, account_id: str | None = None) -> str:
    """Facebook Reels uploader — spec parity with TikTok/IG. Live path lights up at Dec 20 cutover."""
    if not _cfg.posting_live_enabled():
        log.info("[DRY] fb reels upload %s caption=%r", video, caption[:80])
        return "DRY_RUN"
    proxy = _gate_before_upload(account_id, "facebook") if account_id else None
    # Live path (Dec 20): mirrors tiktok_upload — launch_mobile against
    # m.facebook.com/reels/create, set_input_files, fill caption, click Share,
    # then session_store.save + rate_limiter.record_post.
    _ = (proxy,)
    raise NotImplementedError("fb reels live path wired at Dec 20 cutover")


__all__ = ["tiktok_upload", "ig_reels_upload", "fb_reels_upload", "error_classifier"]
