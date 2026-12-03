"""Trending concept scraper — Firecrawl hitting marketplace trending pages.

We don't scrape full catalogs; we just want today's top-selling moods/BPMs to feed
the generator. Pinterest supplies non-marketplace mood language.
"""
from __future__ import annotations

from typing import Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot20.research")

_FIRECRAWL = "https://api.firecrawl.dev/v1/scrape"


_TARGETS = [
    ("https://audiojungle.net/top-sellers", "audiojungle_trending"),
    ("https://www.pond5.com/royalty-free-music/", "pond5_trending"),
    ("https://www.pinterest.com/search/pins/?q=cinematic%20trailer%20music%20moodboard",
     "pinterest_trending"),
]


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=8))
def _scrape(url: str) -> dict[str, Any]:
    key = _cfg.get("FIRECRAWL_API_KEY", required=True)
    r = httpx.post(
        _FIRECRAWL,
        headers={"Authorization": f"Bearer {key}"},
        json={"url": url, "formats": ["markdown"], "waitFor": 2000},
        timeout=60,
    )
    r.raise_for_status()
    return r.json()


def scrape_all() -> int:
    added = 0
    for url, source in _TARGETS:
        try:
            page = _scrape(url)
        except Exception as e:  # noqa: BLE001
            log.warning("scrape failed %s: %s", url, e)
            continue
        md = ((page.get("data") or {}).get("markdown") or "")
        for concept in _extract_concepts(md, source):
            if _upsert(concept, source):
                added += 1
    log.info("research: added=%d new concepts", added)
    return added


def _extract_concepts(markdown: str, source: str) -> list[dict[str, Any]]:
    """Cheap heuristic: pull H2/H3 section titles + capture any trailing BPM hints.

    Groq scoring in src.score refines these; here we only want raw candidates.
    """
    candidates: list[dict[str, Any]] = []
    for line in markdown.splitlines():
        line = line.strip()
        if not line.startswith(("## ", "### ")):
            continue
        title = line.lstrip("# ").strip()
        if 6 <= len(title) <= 80:
            candidates.append({"title": title, "source": source})
    # Dedupe by title
    seen: set[str] = set()
    uniq = []
    for c in candidates:
        key = c["title"].lower()
        if key in seen:
            continue
        seen.add(key)
        uniq.append(c)
    return uniq[:20]


def _upsert(concept: dict[str, Any], source: str) -> int:
    existing = fetch_one("SELECT id FROM bot20_concepts WHERE title = %s", (concept["title"],))
    if existing:
        return 0
    execute(
        "INSERT INTO bot20_concepts (title, source) VALUES (%s, %s)",
        (concept["title"], source),
    )
    return 1
