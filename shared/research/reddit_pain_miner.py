"""PRAW: scan hire/entrepreneur subs for pain signals per category.

Filters titles for "[Hiring]", "need help with", "looking for". Returns
the raw post titles; the assurance gate aggregates signal weight.
"""
from __future__ import annotations

from typing import Any

from ..config import get
from ..logging import get_logger
from .cache import get_or_fetch

log = get_logger("research.reddit_pain")

SUBS = ["forhire", "HireAWriter", "graphic_design", "entrepreneur", "smallbusiness", "marketing"]
PAIN_KEYWORDS = ["hiring", "need help", "looking for", "recommend", "pay for"]


def mine_pain(category_terms: list[str], *, posts_per_sub: int = 25) -> dict[str, Any]:
    key = ",".join(sorted(category_terms))

    def _fetch() -> dict[str, Any]:
        cid = get("BOT11_REDDIT_SCRIPT_CLIENT_ID")
        sec = get("BOT11_REDDIT_SCRIPT_SECRET")
        ua = get("BOT11_REDDIT_USER_AGENT") or "bot11-fiverr-factory/0.1"
        if not cid or not sec or cid.startswith("TODO_"):
            log.info("reddit_pain.not_configured")
            return {"terms": category_terms, "matches": [], "pain_score": 0.0, "note": "no_creds"}
        try:
            import praw  # type: ignore
        except ImportError:
            return {"terms": category_terms, "matches": [], "pain_score": 0.0, "note": "praw_missing"}

        reddit = praw.Reddit(client_id=cid, client_secret=sec, user_agent=ua)
        hits: list[dict[str, Any]] = []
        for sub in SUBS:
            try:
                for post in reddit.subreddit(sub).new(limit=posts_per_sub):
                    title = (post.title or "").lower()
                    if any(k in title for k in PAIN_KEYWORDS) and any(t.lower() in title for t in category_terms):
                        hits.append({"sub": sub, "title": post.title, "score": post.score, "created_utc": post.created_utc})
            except Exception as e:
                log.warning("reddit_pain.sub_failed sub=%s err=%s", sub, e)
        return {
            "terms": category_terms,
            "matches": hits,
            "pain_score": min(1.0, len(hits) / 20.0),
        }

    return get_or_fetch("reddit_pain", f"terms:{key}", _fetch)
