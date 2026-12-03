"""Derive actionable highlights from raw Helix pulls."""
from __future__ import annotations

from typing import Any

from shared.db import fetch_one


def build_highlights(streamer_id: str) -> dict[str, Any]:
    row = fetch_one(
        """
        SELECT display_name, follower_count, avg_viewers_30d, peak_viewers_30d,
               follower_growth_30d, game_mix_jsonb, prime_hours_jsonb
        FROM bot19_streamers WHERE id = %s
        """,
        (streamer_id,),
    )
    if not row:
        return {}

    games = row.get("game_mix_jsonb") or {}
    top_game = max(games.items(), key=lambda kv: kv[1])[0] if games else "unknown"
    hours = row.get("prime_hours_jsonb") or {}
    prime = sorted(((int(k), v) for k, v in hours.items()), key=lambda kv: kv[1], reverse=True)[:3]
    prime_hours = [h for h, _ in prime]

    return {
        "display_name": row.get("display_name"),
        "followers": int(row.get("follower_count") or 0),
        "avg_viewers": float(row.get("avg_viewers_30d") or 0),
        "peak_viewers": int(row.get("peak_viewers_30d") or 0),
        "growth_30d": int(row.get("follower_growth_30d") or 0),
        "top_game": str(top_game),
        "prime_hours_utc": prime_hours,
        "action_items": _action_items(row, top_game, prime_hours),
    }


def _action_items(row: dict[str, Any], top_game: str, prime_hours: list[int]) -> list[str]:
    out: list[str] = []
    avg = float(row.get("avg_viewers_30d") or 0)
    peak = int(row.get("peak_viewers_30d") or 0)
    if peak and avg and peak / avg > 3:
        out.append(f"Your peak ({peak:,}) is 3×+ avg ({avg:,.0f}) — one angle is pulling; build a series around it.")
    if prime_hours:
        out.append(f"Your audience is live during UTC {prime_hours} — schedule the next 4 streams at the top of that window.")
    out.append(f"Top game by stream count: {top_game}. Shift 70% of streams here next month and A/B the thumbnail.")
    return out
