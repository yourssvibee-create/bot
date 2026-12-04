"""Groq 5-axis product scoring.

Axes (each 0-20):
  commission     — commission % × absolute $
  velocity       — orders/week
  content_gap    — few creators pushing (low saturation = high score)
  virality       — product has visual demo potential / strong before-after
  risk           — category is low-risk (non-health, non-regulated)
"""
from __future__ import annotations

from typing import Any

from shared.logging import get_logger

from src.llm import LLMError, score_json

log = get_logger("bot12.score.scorer")


_PROMPT = """Rate this TikTok Shop product 0-20 on 5 axes for affiliate potential.

Product:
- title: {title}
- price: ${price}
- commission: {commission_pct}
- commission $: ${commission_absolute}
- orders last 7 days: {orders_7d}
- creators already pushing it: {creators}
- market: {market}

Return STRICT JSON:
{{
  "commission":  <0-20 int>,
  "velocity":    <0-20 int>,
  "content_gap": <0-20 int>,
  "virality":    <0-20 int>,
  "risk":        <0-20 int>,
  "reasoning":   "<=200 chars"
}}

Rules:
- commission: 15-20 if commission_absolute >= $5 AND commission_pct >= 10%. 10-14 if $2-5. 0-9 below $2.
- velocity: 15-20 if orders_7d >= 500. 10-14 if 100-500. 0-9 below 100.
- content_gap: HIGH score = LOW saturation. 15-20 if creators_already_pushing <= 20. 5-9 if 100+.
- virality: 15-20 if product is visual, has demo, before/after, or problem-solve shape.
  0-5 if commoditized/boring (plain phone case, generic cable).
- risk: 15-20 if gadget/home/beauty/fashion/kitchen. 0-9 if health/supplement/vape/firearm-adjacent.
"""


def score_product(p: dict[str, Any]) -> int:
    prompt = _PROMPT.format(
        title=(p.get("title") or "?")[:200],
        price=p.get("price") or "?",
        commission_pct=p.get("commission_pct") or "?",
        commission_absolute=p.get("commission_absolute") or "?",
        orders_7d=p.get("orders_7d") or "?",
        creators=p.get("creators_already_pushing") or "?",
        market=p.get("market") or "?",
    )
    try:
        obj = score_json(prompt)
    except LLMError:
        return _heuristic(p)
    try:
        total = int(
            int(obj["commission"])
            + int(obj["velocity"])
            + int(obj["content_gap"])
            + int(obj["virality"])
            + int(obj["risk"])
        )
    except (KeyError, TypeError, ValueError) as e:
        log.warning("bad score json %s: %s", obj, e)
        return _heuristic(p)
    return max(0, min(100, total))


def _heuristic(p: dict[str, Any]) -> int:
    score = 40
    ca = p.get("commission_absolute") or 0
    if ca >= 5: score += 15
    elif ca >= 2: score += 8
    orders = p.get("orders_7d") or 0
    if orders >= 500: score += 15
    elif orders >= 100: score += 7
    creators = p.get("creators_already_pushing")
    if creators is not None and creators <= 20: score += 10
    return min(80, score)
