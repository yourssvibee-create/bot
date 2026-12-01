"""Niche deep-dive — feature / pain / gap extractor.

Given a niche query, scrapes top 10 competitor listings via Firecrawl
(when a key is present) or a plain fetch, then sends descriptions to
Groq to extract the common-features / common-pains / gaps triad.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict

import httpx

from shared.config import get, is_placeholder
from shared.logging import get_logger

log = get_logger("bot3.research")


@dataclass
class NicheInsights:
    niche: str
    common_features: list[str]
    common_pains: list[str]
    gaps: list[str]
    competitor_titles: list[str]

    def to_json(self) -> dict:
        return asdict(self)


def _fetch_competitor_text(query: str) -> list[str]:
    """Return a few long descriptions for `query`. Uses Firecrawl search if available."""
    key = get("FIRECRAWL_API_KEY")
    if is_placeholder(key):
        return _plain_etsy_snippets(query)
    try:
        r = httpx.post(
            "https://api.firecrawl.dev/v1/search",
            headers={"Authorization": f"Bearer {key}"},
            json={"query": f"{query} digital product bestseller", "limit": 10},
            timeout=30,
        )
        hits = r.json().get("data", []) if r.status_code == 200 else []
        return [h.get("markdown") or h.get("content", "") for h in hits][:10]
    except Exception as e:  # noqa: BLE001
        log.warning("firecrawl search failed: %s", e)
        return _plain_etsy_snippets(query)


def _plain_etsy_snippets(query: str) -> list[str]:
    try:
        r = httpx.get(
            f"https://www.etsy.com/search?q={query}&is_digital=true",
            headers={"User-Agent": "ominvo/bot3"}, timeout=15,
        )
    except Exception as e:  # noqa: BLE001
        log.warning("etsy fetch failed: %s", e)
        return []
    import re
    titles = re.findall(r'<h3[^>]*>\s*([^<]{10,140})</h3>', r.text)
    return [t.strip() for t in titles[:10]]


def _llm_extract(niche: str, blobs: list[str]) -> NicheInsights | None:
    if is_placeholder(get("GROQ_API_KEY")):
        return None
    try:
        from shared.groq_client import complete_json
    except Exception:  # noqa: BLE001
        return None
    corpus = "\n---\n".join(blobs)[:8000]
    prompt = (
        f"You are a product strategist. Below are the top digital-product listings in the '{niche}' niche. "
        f"Extract JSON {{\"common_features\": [...], \"common_pains\": [...], \"gaps\": [...]}}. "
        f"common_features = things every top listing has. common_pains = complaints or weaknesses hinted at. "
        f"gaps = concrete opportunities a new product can own. 5 items each max, concrete, not generic.\n\n{corpus}"
    )
    try:
        out = complete_json(prompt, max_tokens=800) or {}
        return NicheInsights(
            niche=niche,
            common_features=list(out.get("common_features", []))[:5],
            common_pains=list(out.get("common_pains", []))[:5],
            gaps=list(out.get("gaps", []))[:5],
            competitor_titles=blobs[:10],
        )
    except Exception as e:  # noqa: BLE001
        log.warning("groq niche extract failed: %s", e)
        return None


def _fallback_insights(niche: str, blobs: list[str]) -> NicheInsights:
    return NicheInsights(
        niche=niche,
        common_features=["clear structure", "visually polished", "actionable"],
        common_pains=["too generic", "shallow depth", "no templates included"],
        gaps=["interactive worksheets", "niche-specific examples", "15-day implementation guide"],
        competitor_titles=blobs[:10],
    )


def extract_niche_insights(niche: str) -> NicheInsights:
    blobs = _fetch_competitor_text(niche)
    return _llm_extract(niche, blobs) or _fallback_insights(niche, blobs)
