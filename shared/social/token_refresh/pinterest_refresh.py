from __future__ import annotations

from ..providers.pinterest import Pinterest


def refresh(bot_id: str) -> dict:
    return Pinterest().refresh_token(bot_id)  # type: ignore[return-value]
