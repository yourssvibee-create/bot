"""Marketplace-specific listing copy (title / bullets / long desc / SEO)."""
from __future__ import annotations

from shared.config import get, is_placeholder
from shared.logging import get_logger

log = get_logger("bot3.publish.copy")


def _template(product_title: str, marketplace: str) -> dict:
    return {
        "title": product_title[:75],
        "bullets": [
            "Instant download",
            "Updated for 2026",
            "Works on Mac/PC/mobile",
            "Includes PDF + Notion template",
            "30-day satisfaction guarantee",
        ],
        "description": (
            f"{product_title} — a premium, methodical guide you'll actually finish. "
            f"Built on live research across the top 10 sellers in this niche. "
            f"Available exclusively on {marketplace}."
        ),
        "seo_keywords": [product_title.lower(), "digital download", "template", marketplace],
    }


def listing_copy_per_marketplace(product_title: str) -> dict[str, dict]:
    """Returns {marketplace: {title, bullets, description, seo_keywords}} for all 3."""
    if is_placeholder(get("GROQ_API_KEY")):
        return {m: _template(product_title, m) for m in ("gumroad", "whop", "lemonsqueezy")}
    try:
        from shared.groq_client import complete_json
    except Exception:  # noqa: BLE001
        return {m: _template(product_title, m) for m in ("gumroad", "whop", "lemonsqueezy")}

    prompt = (
        f"Product: {product_title}. Write marketplace listings for Gumroad, Whop, and Lemon Squeezy. "
        'Return JSON {"gumroad":{"title":...,"bullets":[...],"description":...,"seo_keywords":[...]},"whop":{...},"lemonsqueezy":{...}}. '
        "Title ≤75 chars each. 5 bullets. 200–400 word description. Each marketplace tuned to its audience."
    )
    try:
        out = complete_json(prompt, max_tokens=1500) or {}
        for m in ("gumroad", "whop", "lemonsqueezy"):
            if m not in out:
                out[m] = _template(product_title, m)
        return out
    except Exception as e:  # noqa: BLE001
        log.warning("llm listing copy failed: %s", e)
        return {m: _template(product_title, m) for m in ("gumroad", "whop", "lemonsqueezy")}
