"""Reddit API adapter — PRAW-backed script app.

Posts a self-text submission to a target subreddit. Caller passes the
subreddit via `content.extra["subreddit"]` (preferred) or as a first-line
`r/<sub>: <title>` prefix in the caption. A missing subreddit falls through
to "test" rather than guessing a live one.

Env (bot2 .env):
  REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_USERNAME, REDDIT_PASSWORD
  REDDIT_USER_AGENT (default: "bot2-social-factory/0.1")

Until REDDIT_CLIENT_ID is in .env this behaves like the UnregisteredAPIAdapter:
login() raises APINotRegisteredError and the router falls back to Playwright.
"""
from __future__ import annotations

import asyncio
from typing import Any

from shared.config import get, is_placeholder
from shared.logging import get_logger

from ..base_adapter import AdapterError, BasePlatformAdapter, PostContent, PostResult
from ._api_stub import APINotRegisteredError

log = get_logger("bot2.reddit")

MAX_TITLE = 300


class RedditAdapter(BasePlatformAdapter):
    platform = "reddit"
    method = "api"

    def __init__(self, *, dry_run: bool = False) -> None:
        super().__init__(dry_run=dry_run)
        self._reddit: Any = None

    async def login(self) -> None:
        cid = get("REDDIT_CLIENT_ID")
        if is_placeholder(cid):
            raise APINotRegisteredError(
                "Set REDDIT_CLIENT_ID/SECRET/USERNAME/PASSWORD in bot2 .env. "
                "Create a 'script' app at https://www.reddit.com/prefs/apps."
            )
        sec = get("REDDIT_CLIENT_SECRET", required=True)
        user = get("REDDIT_USERNAME", required=True)
        pwd = get("REDDIT_PASSWORD", required=True)
        ua = get("REDDIT_USER_AGENT") or "bot2-social-factory/0.1"
        try:
            import praw  # type: ignore
        except ImportError as e:
            raise AdapterError(f"praw not installed: {e}") from e
        try:
            self._reddit = await asyncio.to_thread(
                praw.Reddit,
                client_id=cid, client_secret=sec,
                username=user, password=pwd, user_agent=ua,
            )
            # Cheap auth smoke test.
            await asyncio.to_thread(lambda: self._reddit.user.me())
        except Exception as e:
            raise AdapterError(f"reddit login failed: {e}") from e

    async def post(self, content: PostContent) -> PostResult:
        if self._reddit is None:
            raise AdapterError("reddit adapter not logged in")
        sub, title, body = _resolve_target(content)
        if self.dry_run:
            log.info("reddit_dry_run",
                     extra={"sub": sub, "title_len": len(title), "body_len": len(body)})
            return PostResult(ok=True, platform=self.platform)
        try:
            submission = await asyncio.to_thread(
                lambda: self._reddit.subreddit(sub).submit(title, selftext=body),
            )
            url = f"https://reddit.com{submission.permalink}"
            return PostResult(ok=True, platform=self.platform, external_url=url)
        except Exception as e:
            return PostResult(ok=False, platform=self.platform, error=str(e)[:300])

    async def verify_posted(self, url: str) -> bool:
        return isinstance(url, str) and "reddit.com/r/" in url

    async def close(self) -> None:
        self._reddit = None


def _resolve_target(content: PostContent) -> tuple[str, str, str]:
    extra = content.extra or {}
    sub = (extra.get("subreddit") or "").strip().lstrip("r/").lstrip("/")
    caption = content.caption or ""
    # First-line override: "r/<sub>: <title>\n<body>"
    lines = caption.splitlines()
    head = lines[0] if lines else ""
    if head.startswith("r/") and ":" in head:
        prefix_sub, _, prefix_title = head[2:].partition(":")
        if not sub:
            sub = prefix_sub.strip()
        title = prefix_title.strip()[:MAX_TITLE]
        body = "\n".join(lines[1:]).strip()
    else:
        title = (extra.get("title") or caption[:MAX_TITLE]).strip()[:MAX_TITLE]
        body = caption if not extra.get("title") else caption
    if not sub:
        sub = "test"
    return sub, title, body
