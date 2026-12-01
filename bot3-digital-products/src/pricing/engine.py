"""3-tier pricing with competitor sweet-spot anchoring.

Groq takes top-10 competitor prices + our content depth signal and
proposes a standard tier within the $9–$49 band, then derives basic
(0.6×) and premium bundle (2.2×). Deterministic fallback anchors to
the median competitor price.
"""
from __future__ import annotations

import json
import statistics
from dataclasses import dataclass, asdict

from shared.config import get, is_placeholder
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot3.pricing")


@dataclass
class Tiers:
    basic: dict
    standard: dict
    premium: dict

    def to_json(self) -> dict:
        return asdict(self)


def _fallback(competitor_prices: list[float]) -> Tiers:
    lo, hi = _cfg.min_price_usd(), _cfg.max_price_usd()
    if competitor_prices:
        med = statistics.median(competitor_prices)
    else:
        med = (lo + hi) / 2
    standard = max(min(round(med, 0), hi), lo)
    basic = max(round(standard * 0.6, 0), lo)
    premium = min(round(standard * 2.2, 0), hi + 50)  # bundles can push above cap
    return Tiers(
        basic={"price": basic, "name": "Starter", "includes": ["Core PDF"]},
        standard={"price": standard, "name": "Standard", "includes": ["Core PDF", "Notion template", "PPTX"]},
        premium={"price": premium, "name": "Premium bundle", "includes": ["Core PDF", "Notion template", "PPTX", "Promo video", "60-min Q&A recording"]},
    )


def _llm(competitor_prices: list[float], niche: str) -> Tiers | None:
    if is_placeholder(get("GROQ_API_KEY")):
        return None
    try:
        from shared.groq_client import complete_json
    except Exception:  # noqa: BLE001
        return None
    prompt = (
        f"You are a pricing strategist. Niche: {niche}. Competitor prices (USD): {competitor_prices}. "
        f"Price band: ${_cfg.min_price_usd()}-${_cfg.max_price_usd()}. "
        'Return JSON {"basic":{"price":N,"name":"...","includes":[...]},"standard":{...},"premium":{...}}. '
        "Standard within band and near sweet spot. Basic ~0.6x of standard. Premium ~2-2.5x bundle."
    )
    try:
        out = complete_json(prompt, max_tokens=500) or {}
        return Tiers(basic=out["basic"], standard=out["standard"], premium=out["premium"])
    except Exception as e:  # noqa: BLE001
        log.warning("groq pricing failed: %s", e)
        return None


def compute_tiers(competitor_prices: list[float], niche: str = "digital products") -> Tiers:
    return _llm(competitor_prices, niche) or _fallback(competitor_prices)
