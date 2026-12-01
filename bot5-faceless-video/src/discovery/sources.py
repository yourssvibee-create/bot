"""Topic candidate sources: YouTube suggest, Reddit hot, Google Trends rising.

Each returns `list[DiscoveredTopic]`. Failures are swallowed with a log
line — discovery must never hard-fail the pipeline.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import httpx

from shared.logging import get_logger

log = get_logger("bot5.discovery.sources")


@dataclass
class DiscoveredTopic:
    title: str
    source: str  # yt_suggest | reddit | pytrends
    raw_signal: float  # pre-ranking relevance 0..1


def yt_suggest(seed: str, *, limit: int = 10) -> list[DiscoveredTopic]:
    """YouTube's suggest endpoint — no auth needed."""
    try:
        r = httpx.get(
            "https://suggestqueries.google.com/complete/search",
            params={"client": "firefox", "ds": "yt", "q": seed},
            timeout=10,
        )
        r.raise_for_status()
        _, suggestions = r.json()
        return [
            DiscoveredTopic(title=s, source="yt_suggest", raw_signal=1.0 - i / max(len(suggestions), 1))
            for i, s in enumerate(suggestions[:limit])
        ]
    except Exception as e:  # noqa: BLE001
        log.warning("yt_suggest failed for %s: %s", seed, e)
        return []


def reddit_hot(subreddit: str, *, limit: int = 15) -> list[DiscoveredTopic]:
    """Public JSON endpoint on www.reddit.com; no OAuth for read-only hot."""
    try:
        r = httpx.get(
            f"https://www.reddit.com/r/{subreddit}/hot.json",
            params={"limit": limit},
            headers={"User-Agent": "ominvo-bot5/0.1"},
            timeout=10,
        )
        r.raise_for_status()
        posts = r.json().get("data", {}).get("children", [])
        out: list[DiscoveredTopic] = []
        for i, p in enumerate(posts):
            d = p.get("data", {})
            title = d.get("title")
            if not title:
                continue
            score = min(float(d.get("ups", 0)) / 5000.0, 1.0)
            out.append(DiscoveredTopic(title=title, source="reddit", raw_signal=score))
        return out
    except Exception as e:  # noqa: BLE001
        log.warning("reddit_hot failed for %s: %s", subreddit, e)
        return []


def pytrends_rising(seed: str, *, geo: str = "US") -> list[DiscoveredTopic]:
    """Rising related queries from Google Trends via pytrends."""
    try:
        from pytrends.request import TrendReq  # heavy import, keep local

        pt = TrendReq(hl="en-US", tz=0)
        pt.build_payload([seed], cat=0, timeframe="now 7-d", geo=geo)
        data = pt.related_queries().get(seed, {}).get("rising")
        if data is None or data.empty:
            return []
        out: list[DiscoveredTopic] = []
        max_val = float(data["value"].max()) or 1.0
        for _, row in data.iterrows():
            out.append(
                DiscoveredTopic(
                    title=str(row["query"]),
                    source="pytrends",
                    raw_signal=min(float(row["value"]) / max_val, 1.0),
                )
            )
        return out
    except Exception as e:  # noqa: BLE001
        log.warning("pytrends_rising failed for %s: %s", seed, e)
        return []


def all_sources(seeds: Iterable[str], subreddits: Iterable[str]) -> list[DiscoveredTopic]:
    out: list[DiscoveredTopic] = []
    for s in seeds:
        out.extend(yt_suggest(s))
        out.extend(pytrends_rising(s))
    for sr in subreddits:
        out.extend(reddit_hot(sr))
    return out
