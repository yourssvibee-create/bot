"""TikTok refresh — exchanges refresh_token for a new access/refresh pair."""
from __future__ import annotations

from ..providers.tiktok import TikTok


def refresh(bot_id: str) -> dict:
    return TikTok().refresh_token(bot_id)  # type: ignore[return-value]
