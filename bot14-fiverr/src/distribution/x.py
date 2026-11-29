"""X (Twitter) poster: primary = rettiwt-api (Node subprocess), secondary =
twscrape pool, tertiary = ChirpAPI managed free tier."""
from __future__ import annotations

import json
import shutil
import subprocess
from typing import Any
from uuid import UUID

from shared.logging import get_logger

from ._base import PostResult, run_fallback

log = get_logger("bot14.dist.x")


def _primary(ctx: dict[str, Any]) -> dict[str, Any]:
    """rettiwt-api is a Node package. We shell out to `npx rettiwt-api tweet`
    using the account's X auth cookie stored in BOT14_X_<username>_AUTH_TOKEN.
    """
    if shutil.which("npx") is None:
        return {"ok": False, "error": "npx not on PATH"}
    user = ctx["account"]["username"]
    try:
        import os as _os
        auth = _os.environ.get(f"BOT14_X_{user.upper()}_AUTH_TOKEN")
        if not auth:
            return {"ok": False, "error": f"no auth cookie for X user {user}"}
        proc = subprocess.run(
            ["npx", "-y", "rettiwt-api", "tweet", "--text", ctx["content"][:280], "--auth", auth],
            capture_output=True, text=True, timeout=60,
        )
        if proc.returncode != 0:
            return {"ok": False, "error": (proc.stderr or proc.stdout)[:400]}
        try:
            data = json.loads(proc.stdout)
            tweet_id = data.get("id") or data.get("rest_id")
        except Exception:
            tweet_id = None
        return {"ok": True, "url": f"https://x.com/{user}/status/{tweet_id}" if tweet_id else None, "raw": proc.stdout[:400]}
    except Exception as e:
        return {"ok": False, "error": f"{type(e).__name__}: {e}"}


def _secondary(ctx: dict[str, Any]) -> dict[str, Any]:
    try:
        import twscrape  # type: ignore  # noqa: F401
    except ImportError:
        return {"ok": False, "error": "twscrape not installed"}
    return {"ok": False, "error": "twscrape pool pending wire-up"}


def _tertiary(ctx: dict[str, Any]) -> dict[str, Any]:
    return {"ok": False, "error": "ChirpAPI tertiary pending signup"}


def post(account_id: UUID | str, content: str, media: list[str], *, gig_id=None) -> PostResult:
    return run_fallback(
        platform="x", account_id=account_id, content=content, media=media,
        chain=[("primary", _primary), ("secondary", _secondary), ("tertiary", _tertiary)],
        gig_id=gig_id,
    )
