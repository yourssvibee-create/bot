"""Reddit scraper — pulls active participants in r/Entrepreneur, r/smallbusiness,
r/marketing who look like creators (post karma, link in profile, etc).

Uses the shared praw client (BOT8_REDDIT_SCRIPT_* creds), so prospects
here are human posters rather than DM targets by default. The qualifier
drops anyone without a reachable follow-on handle.
"""
from __future__ import annotations

from shared.logging import get_logger

from src import config as _cfg
from . import RawProspect

log = get_logger("bot8.discover.reddit")

SUBS = ["Entrepreneur", "smallbusiness", "marketing", "localseo", "digital_marketing"]


def scrape(limit: int = 50) -> list[RawProspect]:
    if not _cfg.has_reddit_creds():
        log.info("reddit scraper skipped — BOT8_REDDIT_SCRIPT_* not set")
        return []
    try:
        import praw
    except Exception:  # noqa: BLE001
        return []
    from shared.config import get

    reddit = praw.Reddit(
        client_id=get("BOT8_REDDIT_SCRIPT_CLIENT_ID"),
        client_secret=get("BOT8_REDDIT_SCRIPT_SECRET"),
        user_agent="bot8-affiliate-prospector/0.1",
    )
    out: list[RawProspect] = []
    per_sub = max(1, limit // max(1, len(SUBS)))
    for sub in SUBS:
        try:
            for post in reddit.subreddit(sub).new(limit=per_sub * 3):
                author = post.author
                if author is None:
                    continue
                try:
                    karma = (author.link_karma or 0) + (author.comment_karma or 0)
                except Exception:  # noqa: BLE001
                    continue
                if karma < 500:  # too fresh
                    continue
                out.append(
                    RawProspect(
                        platform="reddit",
                        handle=str(author.name),
                        profile_url=f"https://reddit.com/user/{author.name}",
                        follower_count=karma,  # using karma as a proxy
                        niche=sub.lower(),
                    )
                )
                if len(out) >= limit:
                    return out
        except Exception as e:  # noqa: BLE001
            log.warning("reddit r/%s failed: %s", sub, e)
            continue
    return out
