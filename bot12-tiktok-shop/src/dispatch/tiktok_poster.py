"""TikTok poster — delegates to Bot 6's mobile Playwright wrapper."""
from __future__ import annotations

from shared.logging import get_logger

log = get_logger("bot12.dispatch.tiktok")


def post(*, account_handle: str, video_path: str, caption: str) -> tuple[str, str]:
    try:
        from shared.session_store import load_session  # type: ignore[import-not-found]
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(f"session_store unavailable: {e}") from e
    try:
        from shared.playwright_base import tiktok_upload  # type: ignore[import-not-found]
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(f"tiktok_upload unavailable: {e}") from e

    session = load_session(platform="tiktok", account_tag=account_handle)
    result = tiktok_upload(session=session, video_path=video_path, caption=caption)
    return str(result.get("post_id", "")), str(result.get("post_url", ""))
