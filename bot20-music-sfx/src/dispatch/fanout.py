"""Fanout orchestrator — one approved track goes to AudioJungle + Pond5 + Bandcamp.

Gumroad bundle is handled separately once N approved tracks accumulate.
"""
from __future__ import annotations

from shared.db import fetch_all
from shared.logging import get_logger

from src.upload import (
    upload_to_audiojungle,
    upload_to_bandcamp,
    upload_to_pond5,
)

log = get_logger("bot20.dispatch")


def dispatch_approved(limit: int = 20) -> dict[str, int]:
    rows = fetch_all(
        "SELECT id FROM bot20_tracks WHERE status = 'approved' ORDER BY approved_at ASC LIMIT %s",
        (limit,),
    )
    stats = {"audiojungle": 0, "pond5": 0, "bandcamp": 0}
    for r in rows:
        tid = str(r["id"])
        if upload_to_audiojungle(tid):
            stats["audiojungle"] += 1
        if upload_to_pond5(tid):
            stats["pond5"] += 1
        if upload_to_bandcamp(tid):
            stats["bandcamp"] += 1
    return stats
