"""Approve / reject a category based on the research bundle.

Decision is persisted to bot14_gig_candidates with the raw reasoning so
rejections can be audited and tuning the thresholds is a one-line change.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

import yaml  # type: ignore

from shared.db import execute
from shared.logging import get_logger

from .scorer import ResearchBundle, collect

log = get_logger("bot14.assurance.gate")

_THRESHOLDS_PATH = Path(__file__).resolve().parent / "thresholds.yaml"


@dataclass
class GateDecision:
    category: str
    verdict: str                    # 'approved' | 'rejected'
    reasoning: str
    suggested_title: Optional[str] = None
    suggested_price: Optional[float] = None
    suggested_packages: Optional[dict[str, Any]] = None
    bundle: Optional[ResearchBundle] = None


def _load_thresholds(category: str) -> dict[str, Any]:
    with _THRESHOLDS_PATH.open("r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    base = dict(cfg.get("default") or {})
    base.update((cfg.get("overrides") or {}).get(category) or {})
    return base


def assess(category: str, *, query_terms: Optional[list[str]] = None) -> GateDecision:
    t = _load_thresholds(category)
    b = collect(category, query_terms=query_terms)

    reasons: list[str] = []
    if b.supply_score > t["supply_max"]:
        reasons.append(f"oversaturated_supply ({b.supply_score:.2f}>{t['supply_max']})")
    if b.demand_score < t["demand_min"]:
        reasons.append(f"low_buyer_demand ({b.demand_score:.2f}<{t['demand_min']})")
    if b.ad_spend_score < t["ad_spend_min"]:
        reasons.append(f"no_commercial_interest ({b.ad_spend_score:.2f}<{t['ad_spend_min']})")
    if b.trend_direction not in t["trend_allow"]:
        reasons.append(f"trend={b.trend_direction} not in {t['trend_allow']}")
    if b.competitor_median_price < t["competitor_median_price_min"]:
        reasons.append(
            f"price_race_to_bottom (median ${b.competitor_median_price:.0f}"
            f" < ${t['competitor_median_price_min']:.0f})"
        )

    if reasons:
        decision = GateDecision(
            category=category, verdict="rejected", reasoning="; ".join(reasons), bundle=b
        )
    else:
        title = (b.winning_titles[0] if b.winning_titles else f"Professional {category} service").strip()[:80]
        price = round(b.competitor_median_price * float(t["price_markup_vs_median"]), 2)
        packages = _suggest_packages(price)
        decision = GateDecision(
            category=category, verdict="approved",
            reasoning="passed all thresholds",
            suggested_title=title, suggested_price=price,
            suggested_packages=packages, bundle=b,
        )

    _persist(decision)
    return decision


def _suggest_packages(basic_price: float) -> dict[str, Any]:
    return {
        "basic": {"price": basic_price, "revisions": 1, "delivery_days": 3},
        "standard": {"price": round(basic_price * 1.75, 2), "revisions": 2, "delivery_days": 2},
        "premium": {"price": round(basic_price * 3.5, 2), "revisions": 3, "delivery_days": 1},
    }


def _persist(d: GateDecision) -> None:
    raw = d.bundle.raw if d.bundle else {}
    execute(
        """
        INSERT INTO bot14_gig_candidates
          (category, supply_score, demand_score, ad_spend_score, trend_direction,
           competitor_median_price, suggested_title, suggested_price,
           suggested_packages, gate_decision, rejection_reason)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb, %s, %s)
        """,
        (
            d.category,
            d.bundle.supply_score if d.bundle else None,
            d.bundle.demand_score if d.bundle else None,
            d.bundle.ad_spend_score if d.bundle else None,
            d.bundle.trend_direction if d.bundle else None,
            d.bundle.competitor_median_price if d.bundle else None,
            d.suggested_title,
            d.suggested_price,
            json.dumps(d.suggested_packages) if d.suggested_packages else None,
            d.verdict,
            d.reasoning if d.verdict == "rejected" else None,
        ),
    )
    log.info("gate.decision category=%s verdict=%s reasons=%s", d.category, d.verdict, d.reasoning)
