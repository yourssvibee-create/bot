"""Per-tier score composition. Each tier's scraper returns its own 0-1
score; the scorer just aggregates + hands the gate a single named record.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class ResearchBundle:
    category: str
    supply_score: float = 0.0
    demand_score: float = 0.0
    ad_spend_score: float = 0.0
    trend_direction: str = "flat"
    competitor_median_price: float = 0.0
    pain_hits: int = 0
    winning_titles: list[str] = field(default_factory=list)
    # Inspiration layer — not gated on, injected into gig generation prompt.
    winning_tags: list[str] = field(default_factory=list)
    description_samples: list[str] = field(default_factory=list)
    tiktok_hooks: list[str] = field(default_factory=list)
    tiktok_captions: list[str] = field(default_factory=list)
    tiktok_hashtags: list[str] = field(default_factory=list)
    fb_ad_hooks: list[str] = field(default_factory=list)
    fb_ad_copy: list[str] = field(default_factory=list)
    pinterest_titles: list[str] = field(default_factory=list)
    instagram_hooks: list[str] = field(default_factory=list)
    instagram_captions: list[str] = field(default_factory=list)
    raw: dict[str, Any] = field(default_factory=dict)


def collect(category: str, *, query_terms: Optional[list[str]] = None) -> ResearchBundle:
    """Run every research tier for `category`. Each tier fails-open to a
    zero score when its creds are TODO_, so the gate still has a decision.
    """
    from shared.research import (
        competitor_analyzer,
        exploding_topics,
        fiverr_scraper,
        google_ads_transparency,
        google_trends,
        meta_ad_library,
        reddit_pain_miner,
        tiktok_creative,
        upwork_scraper,
    )

    terms = query_terms or [category.replace("-", " ")]
    primary = terms[0]

    bundle = ResearchBundle(category=category)

    fv = fiverr_scraper.scrape_category(category)
    bundle.supply_score = float(fv.get("supply_score", 0.0))
    bundle.raw["fiverr"] = fv

    uw = upwork_scraper.scrape_demand(primary)
    bundle.demand_score = float(uw.get("demand_score", 0.0))
    bundle.raw["upwork"] = uw

    meta = meta_ad_library.scrape(primary)
    bundle.ad_spend_score = float(meta.get("ad_spend_score", 0.0))
    bundle.raw["meta_ads"] = meta

    gt = google_trends.trend_90d(primary)
    bundle.trend_direction = str(gt.get("direction", "flat"))
    bundle.raw["google_trends"] = gt

    # Optional (used for suggestions & reporting, not gate rules)
    bundle.raw["tiktok_generic"] = tiktok_creative.scrape_popular_hashtags()
    # Topic-targeted content research across TikTok, Facebook Ads, Pinterest,
    # Instagram — all feed inspiration into spec_generator (never gating).
    try:
        tt = tiktok_creative.scrape_for_topic(primary)
        bundle.tiktok_hooks = list(tt.get("winning_hooks") or [])
        bundle.tiktok_captions = list(tt.get("top_captions") or [])[:8]
        bundle.tiktok_hashtags = list(tt.get("hashtags") or [])[:15]
        bundle.raw["tiktok_topic"] = tt
    except Exception:
        pass
    try:
        from shared.research import inspiration_social as _ins
        fb = _ins.facebook_ads_creative(primary)
        bundle.fb_ad_hooks = list(fb.get("winning_hooks") or [])[:6]
        bundle.fb_ad_copy = list(fb.get("ad_copy_samples") or [])[:6]
        bundle.raw["fb_ads_creative"] = fb
        pn = _ins.pinterest_pins(primary)
        bundle.pinterest_titles = list(pn.get("pin_titles") or [])[:10]
        bundle.raw["pinterest"] = pn
        ig = _ins.instagram_hashtag(primary)
        bundle.instagram_hooks = list(ig.get("winning_hooks") or [])[:5]
        bundle.instagram_captions = list(ig.get("captions") or [])[:6]
        bundle.raw["instagram"] = ig
    except Exception:
        pass
    bundle.raw["google_ads"] = google_ads_transparency.scrape_topic(primary)
    bundle.raw["exploding_topics"] = exploding_topics.scrape_category(category)

    pain = reddit_pain_miner.mine_pain(terms)
    bundle.pain_hits = len(pain.get("matches", []))
    bundle.raw["reddit_pain"] = pain

    comp = competitor_analyzer.top_gigs(primary)
    bundle.competitor_median_price = float(((comp.get("price_corridor") or {}).get("median") or 0))
    bundle.winning_titles = list(comp.get("winning_titles") or [])
    bundle.winning_tags = list(comp.get("winning_tags") or [])
    bundle.description_samples = list(comp.get("description_samples") or [])
    bundle.raw["competitor"] = comp

    return bundle
