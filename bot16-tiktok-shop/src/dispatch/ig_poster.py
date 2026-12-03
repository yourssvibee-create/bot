"""Instagram Reels poster — delegates to Bot 6 mobile Playwright wrapper."""
from __future__ import annotations

from shared.logging import get_logger

log = get_logger("bot16.dispatch.ig")


def post(*, account_handle: str, video_path: str, caption: str) -> tuple[str, str]:
    try:
        from shared.session_store import load_session  # type: ignore[import-not-found]
        from shared.playwright_base import ig_reels_upload  # type: ignore[import-not-found]
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(f"ig helpers unavailable: {e}") from e
    session = load_session(platform="instagram", account_tag=account_handle)
    result = ig_reels_upload(session=session, video_path=video_path, caption=caption)
    return str(result.get("post_id", "")), str(result.get("post_url", ""))
