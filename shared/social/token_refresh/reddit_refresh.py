from __future__ import annotations

from ..providers.reddit import Reddit


def refresh(bot_id: str) -> dict:
    # Script auth re-auths on every call; this confirms creds still work.
    Reddit()._bearer(bot_id)
    return {"ok": True, "note": "reddit script auth verified"}
