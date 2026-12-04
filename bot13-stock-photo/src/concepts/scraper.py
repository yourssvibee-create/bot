"""4-source concept scraper. Pulls trending visual-concept candidates from:
  - Shutterstock trending / featured searches
  - Adobe Stock trending
  - Pinterest Trends (visual validation)
  - iStock / Getty "popular right now" (enterprise-buyer signals)

Each source returns ConceptCandidate rows. The scorer merges + ranks them.
Firecrawl is the fetch primitive; on rate-limit or empty response the source
fails soft (logs + returns []) so one bad source doesn't starve the queue.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

from shared.logging import get_logger
from shared.research.firecrawl_client import scrape as fc_scrape

log = get_logger("bot13.concepts.scraper")


SOURCES = {
    "shutterstock": "https://www.shutterstock.com/explore",
    "adobe":        "https://stock.adobe.com/search?filters[content_type:image]=1&order=relevance",
    "pinterest":    "https://trends.pinterest.com/",
    "getty":        "https://www.gettyimages.com/photos/trending",
}


@dataclass
class ConceptCandidate:
    slug: str
    title: str
    category: str                    # business | lifestyle | isolated | abstract | concept
    seed_keywords: list[str] = field(default_factory=list)
    source: str = "manual"
    raw_signal: dict | None = None   # original ranking cue from the source


def scrape_all(limit_per_source: int = 25) -> list[ConceptCandidate]:
    """Fire one Firecrawl pass per source. Soft-fails per source."""
    out: list[ConceptCandidate] = []
    for src, url in SOURCES.items():
        try:
            items = _scrape_one(src, url, limit_per_source)
            log.info("bot13.concepts.scraped", extra={"source": src, "n": len(items)})
            out.extend(items)
        except Exception as e:
            log.warning("bot13.concepts.scrape_fail", extra={"source": src, "err": str(e)})
    return out


def _scrape_one(source: str, url: str, limit: int) -> list[ConceptCandidate]:
    doc = fc_scrape(url, formats=["markdown", "links"]) or {}
    md = (doc.get("markdown") or "")[:12000]
    links = doc.get("links") or []
    return _extract_phrases(md, links, source, limit)


# ─── Parsing heuristics (source-agnostic, resilient to layout drift) ─────
_STOPWORDS = {
    "stock", "photo", "photos", "image", "images", "royalty", "free",
    "the", "and", "for", "with", "from", "best", "trending", "new",
}


def _extract_phrases(md: str, links: Iterable[str], source: str, limit: int) -> list[ConceptCandidate]:
    import re

    # Grab short bolded/anchored phrases — these are usually the trend chips.
    phrases: list[str] = []
    for m in re.findall(r"\*\*([A-Za-z][A-Za-z0-9 \-&]{2,60})\*\*", md):
        phrases.append(m.strip())
    for m in re.findall(r"\[([A-Za-z][A-Za-z0-9 \-&]{2,60})\]\(", md):
        phrases.append(m.strip())
    for link in links:
        tail = link.rsplit("/", 1)[-1].replace("-", " ").replace("+", " ")
        tail = re.sub(r"[^A-Za-z0-9 ]+", " ", tail).strip()
        if 3 <= len(tail) <= 60 and " " in tail:
            phrases.append(tail)

    # Dedupe, filter stopwords-only, cap to `limit`.
    seen: set[str] = set()
    out: list[ConceptCandidate] = []
    for p in phrases:
        key = p.lower().strip()
        tokens = [t for t in key.split() if t and t not in _STOPWORDS]
        if not tokens or len(tokens) < 2:
            continue
        if key in seen:
            continue
        seen.add(key)
        out.append(ConceptCandidate(
            slug=_slugify(p),
            title=p.title(),
            category=_classify(key),
            seed_keywords=tokens[:8],
            source=source,
            raw_signal={"source": source, "raw": p},
        ))
        if len(out) >= limit:
            break
    return out


def _classify(key: str) -> str:
    """Rough category classifier — Groq scorer can override via total_score."""
    b = {"meeting", "corporate", "office", "ceo", "finance", "startup", "chart", "laptop", "team"}
    l = {"fitness", "yoga", "cooking", "travel", "wellness", "family", "lifestyle", "coffee"}
    i = {"isolated", "white", "object", "tool", "product", "fruit", "food"}
    a = {"gradient", "texture", "pattern", "background", "abstract"}
    c = {"ai", "cyber", "cybersecurity", "sustainability", "remote", "climate", "crypto"}
    toks = set(key.split())
    if toks & c: return "concept"
    if toks & b: return "business"
    if toks & l: return "lifestyle"
    if toks & i: return "isolated"
    if toks & a: return "abstract"
    return "concept"


def _slugify(s: str) -> str:
    import re
    s = re.sub(r"[^A-Za-z0-9]+", "-", s.lower()).strip("-")
    return s[:80]
