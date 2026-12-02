"""Rotation queue over bot13_niches.

Pick the next N niches: unpaused, ordered by (last_run_at NULLS FIRST,
priority DESC). The orchestrator updates last_run_at after pulling.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from shared.db import execute, fetch_all


def next_niches(limit: int = 5) -> list[dict[str, Any]]:
    return fetch_all(
        """
        select id, slug, category, priority, trust_score, metadata
          from bot13_niches
         where is_paused = false
           and (last_run_at is null
                or last_run_at < now() - (cadence_hours || ' hours')::interval)
         order by last_run_at nulls first, priority desc
         limit %s
        """,
        (limit,),
    )


def mark_run(niche_id: str) -> None:
    execute(
        "update bot13_niches set last_run_at = %s where id = %s",
        (datetime.now(timezone.utc), niche_id),
    )


def bump_trust(niche_id: str, delta: int) -> None:
    execute(
        "update bot13_niches set trust_score = greatest(0, least(100, trust_score + %s)) where id = %s",
        (delta, niche_id),
    )


def seed_from_yaml(path: str) -> int:
    """Upsert niches from data/niches.yml. Returns inserted count."""
    import yaml

    with open(path, "r", encoding="utf-8") as f:
        rows = yaml.safe_load(f) or []
    n = 0
    for r in rows:
        execute(
            """
            insert into bot13_niches (slug, category, priority, cadence_hours, metadata)
            values (%s, %s, %s, %s, %s)
            on conflict (slug) do update set
              category = excluded.category,
              priority = excluded.priority,
              cadence_hours = excluded.cadence_hours
            """,
            (r["slug"], r["category"], r.get("priority", 50),
             r.get("cadence_hours", 24), r.get("metadata", {})),
        )
        n += 1
    return n
