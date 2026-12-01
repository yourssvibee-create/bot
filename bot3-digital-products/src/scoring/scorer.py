"""5-axis Groq scorer for digital products.

Each opportunity gets a 0-100 score along:
  1. Sales velocity (recent sales signal from source)
  2. Price fit ($9-$49 impulse band with 3x markup headroom)
  3. Cloneability (Groq boolean: can we build a better version, not a protected IP?)
  4. Saturation (source maturity: Reddit/PH earlier, Gumroad/Etsy later)
  5. Keyword demand (pytrends 7d trend)
"""
from __future__ import annotations

from dataclasses import dataclass, asdict

from shared.config import get, is_placeholder
from shared.logging import get_logger

from src.discovery.scrape import Opportunity

log = get_logger("bot3.scoring")


@dataclass
class Score:
    total: int
    velocity: int
    price: int
    cloneability: int
    saturation: int
    keyword: int
    detail: dict

    def to_json(self) -> dict:
        return asdict(self)


def _velocity(opp: Opportunity) -> int:
    if opp.observed_sales is not None and opp.observed_sales > 100:
        return 20
    # Infer: Reddit/PH upvotes signal demand too.
    ups = (opp.raw or {}).get("ups", 0)
    if isinstance(ups, (int, float)) and ups > 500:
        return 18
    if isinstance(ups, (int, float)) and ups > 100:
        return 12
    return 8


def _price(opp: Opportunity, lo: int = 9, hi: int = 49) -> int:
    p = opp.observed_price
    if p is None:
        return 10
    if lo <= p <= hi:
        return 20
    if p < lo:
        return 7  # too cheap — hard to justify 3x
    if p > hi * 1.5:
        return 5
    return 12


def _saturation(source: str) -> int:
    early = {"producthunt", "reddit"}
    late = {"gumroad", "envato", "etsy"}
    if source in early:
        return 20
    if source in late:
        return 10
    return 15


def _keyword(title: str) -> int:
    # Light heuristic: titles with multiple words covering a buyer intent.
    words = title.lower().split()
    strong = {"template", "pack", "kit", "guide", "course", "tracker", "planner", "system", "prompt"}
    hits = sum(1 for w in words if w in strong)
    return min(5 + hits * 5, 20)


def _cloneability_llm(title: str) -> tuple[int, str]:
    if is_placeholder(get("GROQ_API_KEY")):
        return 12, "no_llm"
    try:
        from shared.groq_client import complete_json
    except Exception:  # noqa: BLE001
        return 12, "no_llm"
    prompt = (
        "You are a digital-product analyst. Can this product be reproduced legally "
        "and competitively by a new seller with AI tools? Return JSON "
        '{"score": 0..20, "reason": "..."}. Block (score=0) if it names a copyrighted '
        "character, is a protected trademark, or is one-of-a-kind artist work. "
        f"TITLE: {title}"
    )
    try:
        out = complete_json(prompt, max_tokens=200) or {}
        return int(out.get("score", 12)), str(out.get("reason", ""))
    except Exception as e:  # noqa: BLE001
        log.warning("groq clone score failed: %s", e)
        return 12, "llm_error"


def score_opportunity(opp: Opportunity) -> Score | None:
    clone_pts, clone_reason = _cloneability_llm(opp.title)
    if clone_pts == 0:
        log.info("clone reject %s (%s)", opp.title[:60], clone_reason)
        return None
    vel = _velocity(opp)
    pr = _price(opp)
    sat = _saturation(opp.source)
    kw = _keyword(opp.title)
    total = vel + pr + clone_pts + sat + kw
    return Score(
        total=total, velocity=vel, price=pr, cloneability=clone_pts,
        saturation=sat, keyword=kw,
        detail={"clone_reason": clone_reason},
    )
