"""Meta refresh — fb_exchange_token for LL user tokens; page tokens never expire."""
from __future__ import annotations

from ..providers.meta import Meta


def refresh(bot_id: str) -> dict:
    return Meta().refresh_token(bot_id)  # type: ignore[return-value]
