"""Score every new concept with Groq JSON mode."""
from __future__ import annotations

from typing import Any

from shared.db import execute, fetch_all
from shared.logging import get_logger

from src import config as _cfg, llm

log = get_logger("bot16.score")


def score_concepts(limit: int = 50) -> int:
    rows = fetch_all(
        "SELECT id, title, source FROM bot16_concepts WHERE status = 'new' ORDER BY scraped_at ASC LIMIT %s",
        (limit,),
    )
    scored = 0
    for r in rows:
        try:
            payload = llm.score_json(_prompt(r))
        except Exception as e:  # noqa: BLE001
            log.warning("score failed %s: %s", r["title"], e)
            continue
        demand = _clamp(payload.get("demand"))
        saturation = _clamp(payload.get("saturation"))
        marketability = _clamp(payload.get("marketability"))
        total = round(0.4 * demand + 0.3 * (100 - saturation) + 0.3 * marketability, 2)
        execute(
            """
            UPDATE bot16_concepts SET demand_score = %s, saturation = %s, marketability = %s,
                                      total_score = %s, bpm_target = %s, genre = %s, mood = %s,
                                      status = 'scored'
            WHERE id = %s
            """,
            (
                demand, saturation, marketability, total,
                payload.get("bpm"), payload.get("genre"), payload.get("mood"),
                r["id"],
            ),
        )
        scored += 1
    return scored


def _prompt(row: dict[str, Any]) -> str:
    return (
        "Score this stock-audio concept on three 0-100 scales and return a JSON object.\n"
        f'Concept: "{row["title"]}" (source: {row["source"]}).\n'
        'Return exactly: {"demand": 0-100, "saturation": 0-100, "marketability": 0-100, '
        '"bpm": int, "genre": "<one word>", "mood": "<one word>"}. '
        "Demand = buyer search volume. Saturation = competing items on marketplaces. "
        "Marketability = ease of licensing commercially."
    )


def _clamp(x: Any) -> float:
    try:
        return max(0.0, min(100.0, float(x)))
    except (TypeError, ValueError):
        return 0.0
