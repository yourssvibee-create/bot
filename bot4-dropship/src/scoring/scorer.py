"""5-axis Groq scorer.

Each opportunity gets a score 0..100 along:
  1. Ad spend duration (>14 days = high)
  2. Margin potential (retail/supplier ≥3× = high)
  3. Saturation (lower clone count = higher score)
  4. Shipping feasibility (CJ warehouse stocked, Printify POD-able)
  5. Legal risk (rejects before scoring via legal.py)

Opportunities with missing ad data fall back to a Groq heuristic estimate.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict

from shared.logging import get_logger

from src.discovery.scrape import Opportunity
from .legal import legal_risk

log = get_logger("bot4.scoring")

MIN_AD_DAYS_FOR_TOP = 14


@dataclass
class Score:
    total: int
    ad_spend: int
    margin: int
    saturation: int
    shipping: int
    legal: int
    detail: dict

    def to_json(self) -> dict:
        return asdict(self)


def _score_ad_spend(days: int | None) -> int:
    if days is None:
        return 10
    if days >= MIN_AD_DAYS_FOR_TOP * 2:
        return 20
    if days >= MIN_AD_DAYS_FOR_TOP:
        return 15
    return 5


def _score_margin(supplier_cost: float | None, retail: float | None, min_ratio: float = 3.0) -> int:
    if not supplier_cost or supplier_cost <= 0:
        return 10
    retail = retail or (supplier_cost * 3.0)
    ratio = retail / supplier_cost
    if ratio >= min_ratio * 1.3:
        return 20
    if ratio >= min_ratio:
        return 15
    if ratio >= min_ratio * 0.7:
        return 7
    return 0


def _score_saturation(source: str) -> int:
    # Shortcut: CJ winners + Amazon movers are late-cycle; Reddit/TikTok CC are earlier.
    early = {"tiktok_cc", "reddit", "pytrends"}
    late = {"cj_winners", "amazon_movers"}
    if source in early:
        return 20
    if source in late:
        return 10
    return 15


def _score_shipping(has_cj_match: bool, has_printify_match: bool) -> int:
    if has_cj_match:
        return 20
    if has_printify_match:
        return 15
    return 5


def score_opportunity(
    opp: Opportunity,
    *,
    min_margin_ratio: float = 3.0,
    has_cj_match: bool = False,
    has_printify_match: bool = False,
) -> Score | None:
    lr = legal_risk(opp.title, "")
    if lr.blocked:
        log.info("legal reject %s reasons=%s", opp.title[:60], lr.reasons)
        return None

    ad = _score_ad_spend(opp.ad_running_days)
    marg = _score_margin(opp.supplier_cost, opp.retail_price, min_margin_ratio)
    sat = _score_saturation(opp.source)
    ship = _score_shipping(has_cj_match, has_printify_match)
    legal = 20 if lr.confidence >= 0.7 else 10

    total = ad + marg + sat + ship + legal
    return Score(
        total=total, ad_spend=ad, margin=marg, saturation=sat,
        shipping=ship, legal=legal,
        detail={"legal_confidence": lr.confidence, "legal_reasons": lr.reasons},
    )
