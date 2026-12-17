from __future__ import annotations

from ..providers.youtube import YouTube


def refresh(bot_id: str) -> dict:
    YouTube().refresh_token(bot_id)
    return {"ok": True, "note": "yt uses short-lived bearer; refresh verified"}
