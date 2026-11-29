"""Reddit poster: primary = praw, secondary = asyncpraw, tertiary = Playwright."""
from __future__ import annotations

from typing import Any
from uuid import UUID

from shared.config import get, is_placeholder
from shared.logging import get_logger

from ._base import PostResult, run_fallback

log = get_logger("bot14.dist.reddit")


def _creds():
    cid = get("BOT14_REDDIT_SCRIPT_CLIENT_ID")
    sec = get("BOT14_REDDIT_SCRIPT_SECRET")
    ua = get("BOT14_REDDIT_USER_AGENT") or "bot14-fiverr-factory/0.1"
    return cid, sec, ua


def _primary(ctx: dict[str, Any]) -> dict[str, Any]:
    cid, sec, ua = _creds()
    if not cid or is_placeholder(cid):
        return {"ok": False, "error": "reddit creds not set"}
    try:
        import praw  # type: ignore
    except ImportError:
        return {"ok": False, "error": "praw not installed"}
    try:
        reddit = praw.Reddit(client_id=cid, client_secret=sec, user_agent=ua,
                             username=ctx["account"]["username"],
                             password=get("BOT14_REDDIT_SCRIPT_PASSWORD") or "")
        # Caller passes subreddit via content; convention: first line "r/<sub>: <title>".
        sub, title, body = _split(ctx["content"])
        s = reddit.subreddit(sub)
        submission = s.submit(title, selftext=body)
        return {"ok": True, "url": f"https://reddit.com{submission.permalink}", "raw": submission.id}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def _secondary(ctx: dict[str, Any]) -> dict[str, Any]:
    try:
        import asyncpraw  # type: ignore  # noqa: F401
    except ImportError:
        return {"ok": False, "error": "asyncpraw not installed"}
    return {"ok": False, "error": "asyncpraw secondary pending wire-up"}


def _tertiary(ctx: dict[str, Any]) -> dict[str, Any]:
    return {"ok": False, "error": "reddit playwright pending wire-up"}


def _split(content: str) -> tuple[str, str, str]:
    lines = content.splitlines()
    head = lines[0] if lines else ""
    if head.startswith("r/") and ":" in head:
        sub, _, title = head[2:].partition(":")
        return sub.strip(), title.strip()[:300], "\n".join(lines[1:]).strip()
    # Fallback: dump into a safe default sub.
    return "test", content[:280], content


def post(account_id: UUID | str, content: str, media: list[str], *, gig_id=None) -> PostResult:
    return run_fallback(
        platform="reddit", account_id=account_id, content=content, media=media,
        chain=[("primary", _primary), ("secondary", _secondary), ("tertiary", _tertiary)],
        gig_id=gig_id,
    )
