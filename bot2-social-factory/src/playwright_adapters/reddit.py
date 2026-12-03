"""Reddit Playwright adapter — fallback when PRAW creds aren't set.

Uses old.reddit.com's submit flow because the new reddit DOM churns weekly;
old.reddit is stable text HTML and still accepts submissions.
"""
from __future__ import annotations

from typing import Any

from shared.config import get

from ..base_adapter import AdapterError, PostContent, PostResult
from ._base import PlaywrightAdapter
from . import _post_helpers as ph


class RedditAdapter(PlaywrightAdapter):
    platform = "reddit"
    home_url = "https://old.reddit.com/"
    login_url = "https://old.reddit.com/login"
    logged_in_selector = "a.user"
    PREFER_API = True

    async def _attempt_credential_login(self, page: Any) -> None:
        user = get("REDDIT_USERNAME", required=True)
        pwd = get("REDDIT_PASSWORD", required=True)
        try:
            await page.goto(self.login_url, wait_until="domcontentloaded")
            await ph.safe_fill(page, "input[name='user']", user)
            await ph.safe_fill(page, "input[name='passwd']", pwd)
            await ph.safe_click(page, "button[type='submit']")
        except Exception as e:
            raise NotImplementedError(f"reddit: login selectors drifted ({e})")

    async def post(self, content: PostContent) -> PostResult:
        if self.dry_run:
            return PostResult(ok=True, platform=self.platform)
        if self._page is None:
            raise AdapterError("reddit: login() must run first")
        sub, title, body = _resolve_target(content)
        page = self._page
        try:
            await page.goto(f"https://old.reddit.com/r/{sub}/submit?selftext=true",
                            wait_until="domcontentloaded")
            await ph.pause()
            # SELECTOR_TODO: verify live UI 2026-12-03 — old.reddit submit form
            await ph.safe_fill(page, "textarea[name='title']", title)
            await ph.safe_fill(page, "textarea[name='text']", body)
            await ph.pause()
            await ph.safe_click(page, "button.btn:has-text('submit')")
            await page.wait_for_url("**/comments/**", timeout=20_000)
            url = page.url
        except Exception as e:
            return PostResult(ok=False, platform=self.platform, error=str(e)[:300])
        return PostResult(ok=True, platform=self.platform, external_url=url)

    async def verify_posted(self, url: str) -> bool:
        return isinstance(url, str) and "reddit.com/r/" in url and "/comments/" in url


def _resolve_target(content: PostContent) -> tuple[str, str, str]:
    extra = content.extra or {}
    sub = (extra.get("subreddit") or "").strip().lstrip("r/").lstrip("/")
    caption = content.caption or ""
    lines = caption.splitlines()
    head = lines[0] if lines else ""
    if head.startswith("r/") and ":" in head:
        prefix_sub, _, prefix_title = head[2:].partition(":")
        if not sub:
            sub = prefix_sub.strip()
        title = prefix_title.strip()[:300]
        body = "\n".join(lines[1:]).strip()
    else:
        title = (extra.get("title") or caption[:300]).strip()[:300]
        body = caption if not extra.get("title") else caption
    if not sub:
        sub = "test"
    return sub, title, body
