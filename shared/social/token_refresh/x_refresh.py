from __future__ import annotations

# OAuth 1.0a tokens do not expire; re-authorization requires user action.
def refresh(bot_id: str) -> dict:
    return {"ok": True, "note": "x oauth1 tokens do not expire"}
