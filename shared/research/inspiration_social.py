"""Social content inspiration — pull winning creative patterns for a service
query from Facebook Ads Library, Pinterest, and Instagram.

All three use Firecrawl against public pages (no auth tokens required).
Results are cached via shared.research.cache.

Consumed by: bot11.assurance.scorer → bot11.gig_builder.spec_generator
"""
from __future__ import annotations

import re
from typing import Any
from urllib.parse import quote

from .cache import get_or_fetch
from .firecrawl_client import scrape

_HASHTAG_RE = re.compile(r"#([A-Za-z0-9_]{3,40})")
_CAPTION_RE = re.compile(r"^(.{15,180})$", re.M)
_HOOK_PHRASES = (
    "pov:", "wait until", "the secret to", "nobody talks about",
    "how to", "this is why", "i will show you", "the only way",
    "stop doing", "before you", "if you want",
)


def _clean_lines(md: str, *, max_n: int = 15, min_len: int = 20) -> list[str]:
    """Pull the short, human-looking copy lines out of a markdown dump."""
    out: list[str] = []
    for m in _CAPTION_RE.findall(md):
        s = m.strip()
        if not s or len(s) < min_len:
            continue
        if s.startswith(("http", "www.", "[", "![", "|", "---", "###", "##", "#")):
            continue
        if s.count("|") > 2 or s.count("`") > 2:
            continue
        out.append(s)
        if len(out) >= max_n:
            break
    return out


# ─── Facebook Ads Library ────────────────────────────────────────────────
# Public search endpoint; no FB token needed. Returns creative text from
# currently-running ads matching the service term. Signal: what wording is
# converting enough to pay for impressions.
def facebook_ads_creative(query: str) -> dict[str, Any]:
    def _fetch() -> dict[str, Any]:
        url = (
            "https://www.facebook.com/ads/library/"
            f"?active_status=active&ad_type=all&country=US&q={quote(query)}&search_type=keyword_unordered"
        )
        resp = scrape(url, formats=["markdown"])
        md = ((resp or {}).get("data") or {}).get("markdown", "") or ""
        captions = _clean_lines(md, max_n=12)
        hashtags = list(dict.fromkeys(_HASHTAG_RE.findall(md)))[:20]
        hooks = [c for c in captions if any(c.lower().startswith(h) for h in _HOOK_PHRASES)][:6]
        return {
            "query": query,
            "ad_copy_samples": captions,
            "winning_hooks": hooks,
            "hashtags": hashtags,
        }
    return get_or_fetch("fb_ads_creative", f"query:{query}", _fetch)


# ─── Pinterest ───────────────────────────────────────────────────────────
# Public pins search. Pin titles are tight, SEO-shaped sentences — great
# inspiration for gig titles and image thumbnail copy.
def pinterest_pins(query: str) -> dict[str, Any]:
    def _fetch() -> dict[str, Any]:
        url = f"https://www.pinterest.com/search/pins/?q={quote(query)}"
        resp = scrape(url, formats=["markdown"])
        md = ((resp or {}).get("data") or {}).get("markdown", "") or ""
        titles = _clean_lines(md, max_n=15, min_len=15)
        hashtags = list(dict.fromkeys(_HASHTAG_RE.findall(md)))[:15]
        return {
            "query": query,
            "pin_titles": titles,
            "hashtags": hashtags,
        }
    return get_or_fetch("pinterest", f"pins:{query}", _fetch)


# ─── Instagram ───────────────────────────────────────────────────────────
# IG's own pages are increasingly auth-walled; use imginn (public mirror of
# public IG hashtag pages) as a reliable Firecrawl target.
def instagram_hashtag(query: str) -> dict[str, Any]:
    def _fetch() -> dict[str, Any]:
        tag = re.sub(r"[^a-z0-9]", "", query.lower())
        if not tag:
            return {"query": query, "captions": [], "hashtags": []}
        url = f"https://imginn.com/tag/{tag}/"
        resp = scrape(url, formats=["markdown"])
        md = ((resp or {}).get("data") or {}).get("markdown", "") or ""
        captions = _clean_lines(md, max_n=12)
        hashtags = list(dict.fromkeys(_HASHTAG_RE.findall(md)))[:20]
        hooks = [c for c in captions if any(c.lower().startswith(h) for h in _HOOK_PHRASES)][:5]
        return {
            "query": query,
            "captions": captions,
            "winning_hooks": hooks,
            "hashtags": hashtags,
        }
    return get_or_fetch("instagram", f"tag:{query}", _fetch)
