"""Firecrawl-powered scrape of Etsy trending + Pinterest Trends + Reddit.

Each helper returns a list of concept hints the orchestrator feeds to
Groq for prompt generation.
"""
from __future__ import annotations

from typing import Any

from shared.logging import get_logger
from shared.research.firecrawl import scrape  # existing helper in shared/

log = get_logger("bot13.trend_scraper")


def etsy_trending(category: str) -> list[str]:
    url = f"https://www.etsy.com/trending/{category}"
    try:
        md = scrape(url, formats=["markdown"]).get("markdown", "")
    except Exception as e:
        log.warning("etsy_trending scrape failed: %s", e)
        return []
    return _extract_phrases(md, limit=20)


def pinterest_trends(niche: str) -> list[str]:
    url = f"https://trends.pinterest.com/?q={niche.replace(' ', '%20')}"
    try:
        md = scrape(url, formats=["markdown"]).get("markdown", "")
    except Exception as e:
        log.warning("pinterest_trends scrape failed: %s", e)
        return []
    return _extract_phrases(md, limit=15)


def reddit_niche_signals(subreddit: str) -> list[str]:
    url = f"https://old.reddit.com/r/{subreddit}/top/?t=week"
    try:
        md = scrape(url, formats=["markdown"]).get("markdown", "")
    except Exception as e:
        log.warning("reddit scrape failed: %s", e)
        return []
    return _extract_phrases(md, limit=15)


def _extract_phrases(md: str, *, limit: int) -> list[str]:
    if not md:
        return []
    lines = [l.strip() for l in md.splitlines() if 3 < len(l.strip()) < 100]
    seen: set[str] = set()
    out: list[str] = []
    for l in lines:
        norm = l.lower().strip("# *-_[]()")
        if not norm or norm in seen:
            continue
        seen.add(norm)
        out.append(norm)
        if len(out) >= limit:
            break
    return out
