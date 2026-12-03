"""Groq 5-axis prospect scoring (0-100 total).

Axes (each 0-20):
  - niche_fit        — SMB / local-biz / marketing / reputation relevance
  - engagement       — likes/comments per follower vs platform norm
  - cadence          — posts/week over last 30 days
  - geo              — US/CA/UK/AU/NZ audience (if signal present)
  - monetization     — bio/link evidence of being open to partnerships
"""
from __future__ import annotations

from typing import Any

from shared.logging import get_logger

from src.llm import LLMError, score_json

log = get_logger("bot8.qualify.scorer")


_PROMPT = """You rate creators 0-20 on 5 axes to decide if they'd be a good affiliate
for Ominvo (a reputation management / Google-reviews SaaS for small local businesses).

Return STRICT JSON with this exact shape and nothing else:
{{
  "niche_fit": <0-20 int>,
  "engagement": <0-20 int>,
  "cadence": <0-20 int>,
  "geo": <0-20 int>,
  "monetization": <0-20 int>,
  "reasoning": "<=200 chars"
}}

Signals you have:
- platform: {platform}
- handle: @{handle}
- follower_count: {followers}
- engagement_rate: {er}
- niche tag: {niche}
- bio: {bio}
- recent posts summary (may be empty): {posts}
- location hints (may be empty): {loc}

Rules:
- niche_fit: give 15-20 only if they clearly serve SMBs, local biz, or talk marketing.
  Give 0-5 for off-topic (fitness, personal finance, gaming, lifestyle).
- engagement: 15-20 for >3% ER. 10-14 for 1-3%. 0-9 below 1% or unknown.
- cadence: unknown → 10. visibly posts weekly → 15+. daily → 20.
- geo: English-speaking US/CA/UK/AU/NZ signals → 15-20. Mixed or non-English → 5-10.
- monetization: bio/link mentions "DM for collabs", "sponsor", "affiliate", website
  footer with contact → 15-20. No signal at all → 5-10. Explicitly says no DMs → 0.
"""


def score_prospect(prospect: dict[str, Any]) -> int:
    """Returns total 0-100. Raises LLMError only if every provider failed."""
    prompt = _PROMPT.format(
        platform=prospect.get("platform", ""),
        handle=prospect.get("handle", ""),
        followers=prospect.get("follower_count") or "?",
        er=prospect.get("engagement_rate") or "?",
        niche=prospect.get("niche") or "?",
        bio=(prospect.get("bio") or "")[:400],
        posts=(prospect.get("recent_posts_summary") or "")[:400],
        loc=prospect.get("location") or "?",
    )
    try:
        obj = score_json(prompt)
    except LLMError:
        # Conservative fallback so one bad batch doesn't block the pipeline.
        return _heuristic_score(prospect)
    try:
        total = int(
            int(obj["niche_fit"])
            + int(obj["engagement"])
            + int(obj["cadence"])
            + int(obj["geo"])
            + int(obj["monetization"])
        )
    except (KeyError, TypeError, ValueError) as e:
        log.warning("bad score json %s: %s", obj, e)
        return _heuristic_score(prospect)
    return max(0, min(100, total))


def _heuristic_score(prospect: dict[str, Any]) -> int:
    """Floor so we don't lose a batch if Groq is down: niche-tag based."""
    niche = (prospect.get("niche") or "").lower()
    strong = {"reputation", "local-seo", "smb-marketing", "dental", "home-services"}
    base = 55 if niche in strong else 40
    fc = int(prospect.get("follower_count") or 0)
    if 5_000 <= fc <= 30_000:
        base += 10
    elif fc > 30_000:
        base += 5
    return min(85, base)
