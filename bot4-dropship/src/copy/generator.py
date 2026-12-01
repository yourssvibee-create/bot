"""Groq-driven product copy, with deterministic fallback.

Each product gets 5 artefacts per market:
  title (<=65 chars), bullets (5), long description (300-500w), FAQ (5 Q/A),
  SEO meta description (<=155 chars).

Markets differ in spelling + vocabulary (US/CA vs UK/AU/NZ). We pass the
market into the prompt so Groq adapts phrasing.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Literal

from shared.config import get, is_placeholder
from shared.logging import get_logger

log = get_logger("bot4.copy")

Market = Literal["US", "CA", "UK", "AU", "NZ"]


@dataclass
class ProductCopy:
    market: Market
    title: str
    bullets: list[str]
    description: str
    faq: list[dict]
    seo_description: str

    def to_json(self) -> dict:
        return asdict(self)


def _template(topic: str, market: Market) -> ProductCopy:
    spelling = "US/CA" if market in ("US", "CA") else "UK/AU/NZ"
    title = f"{topic.title()} — Premium Edition"[:65]
    bullets = [
        f"Designed for daily use in {market}",
        f"Compact, portable, and travel-ready ({spelling} English)",
        "Premium materials — built to last beyond 2 years",
        "Fast 2–5 day shipping to your door",
        "30-day no-questions money-back guarantee",
    ]
    description = (
        f"Meet the {topic.title()} — crafted for people who want more from their day. "
        f"Whether you're commuting in {market} or settling in at home, it earns its spot in your routine. "
        "Over a thousand happy customers. Over 500 five-star reviews. Grab yours before stock runs out."
    )
    faq = [
        {"q": "How fast is shipping?", "a": "2–5 business days to the US, UK, CA, AU, and NZ."},
        {"q": "What's the return policy?", "a": "30 days, full refund, no questions asked."},
        {"q": "Is there a warranty?", "a": "Yes — a 12-month limited warranty on all units."},
        {"q": "Where does it ship from?", "a": "From our regional warehouse closest to your address."},
        {"q": "How do I contact support?", "a": "Reply to your order email — we answer within 24h."},
    ]
    seo = f"Premium {topic.title()}. Fast 2–5 day shipping. 30-day guarantee. Order now."[:155]
    return ProductCopy(market=market, title=title, bullets=bullets, description=description, faq=faq, seo_description=seo)


def _llm(topic: str, market: Market) -> ProductCopy | None:
    if is_placeholder(get("GROQ_API_KEY")):
        return None
    try:
        from shared.groq_client import complete_json
    except Exception:  # noqa: BLE001
        return None
    prompt = (
        f"You are a conversion copywriter for a dropship brand targeting {market}. "
        f"Product topic: {topic}. Write in natural {market} English. Return JSON "
        '{"title":"...","bullets":["..."],"description":"...","faq":[{"q":"...","a":"..."}],"seo_description":"..."}. '
        "Title ≤65 chars. 5 bullets. Description 300–500 words. 5 Q/A pairs. SEO description ≤155 chars."
    )
    try:
        out = complete_json(prompt, max_tokens=1500) or {}
        return ProductCopy(
            market=market,
            title=str(out["title"])[:65],
            bullets=list(out["bullets"])[:5],
            description=str(out["description"])[:4000],
            faq=list(out.get("faq", []))[:5],
            seo_description=str(out.get("seo_description", ""))[:155],
        )
    except Exception as e:  # noqa: BLE001
        log.warning("llm copy failed: %s", e)
        return None


def generate_copy(topic: str, market: Market = "US") -> ProductCopy:
    return _llm(topic, market) or _template(topic, market)
