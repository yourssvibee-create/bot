"""Bot 20 lifecycle.

Winner: ≥5 downloads/sales in 60d → 3 more tracks in same mood/use_case.
Viral: ≥25 downloads OR 1 extended commercial license → full pack expansion
  (20 tracks, dedicated Gumroad page, Bandcamp album). REPLACES winner.
Loser: 0 sales in 90d → archive from Gumroad packs. Keep AudioJungle/Pond5.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from shared.db import execute, fetch_all
from shared.logging import get_logger

log = get_logger("bot16.scheduler.lifecycle")

WINNER_SALES = 5
WINNER_WINDOW_DAYS = 60
VIRAL_SALES = 25
LOSER_WINDOW_DAYS = 90


@dataclass(frozen=True)
class Verdict:
    track_id: str
    stage: str
    reason: str


def _sales_count(track_id: str, within_days: int | None = None) -> int:
    if within_days is None:
        rows = fetch_all(
            "SELECT COALESCE(SUM(sales),0) AS c FROM bot16_track_sales WHERE track_id = %s",
            (track_id,),
        )
    else:
        since = datetime.now(tz=timezone.utc) - timedelta(days=within_days)
        rows = fetch_all(
            "SELECT COALESCE(SUM(sales),0) AS c FROM bot16_track_sales "
            "WHERE track_id = %s AND day >= %s",
            (track_id, since.date()),
        )
    return int(rows[0]["c"]) if rows else 0


def classify(track: dict) -> Verdict:
    tid = str(track["id"])
    created = track.get("created_at")
    now = datetime.now(tz=timezone.utc)
    sales_window = _sales_count(tid, within_days=WINNER_WINDOW_DAYS)
    extended_license = bool(track.get("extended_license"))
    if sales_window >= VIRAL_SALES or extended_license:
        return Verdict(tid, "viral",
                       f"sales_60d={sales_window} extended={extended_license}")
    if sales_window >= WINNER_SALES:
        return Verdict(tid, "winner", f"sales_60d={sales_window}")
    if created and created < now - timedelta(days=LOSER_WINDOW_DAYS):
        if _sales_count(tid) == 0:
            return Verdict(tid, "loser", "0 sales in 90d")
    return Verdict(tid, "baseline", "in-flight")


def apply_verdict(v: Verdict) -> None:
    if v.stage == "loser":
        execute(
            """
            UPDATE bot16_track_listings
            SET status = 'archived'
            WHERE track_id = %s AND marketplace = 'gumroad' AND status = 'live'
            """,
            (v.track_id,),
        )
        log.info("archived_gumroad", extra={"track_id": v.track_id})


def run_round(limit: int = 200) -> list[Verdict]:
    rows = fetch_all(
        """
        SELECT id, created_at, extended_license
        FROM bot16_tracks
        WHERE id IN (SELECT track_id FROM bot16_track_listings WHERE status = 'live')
        ORDER BY created_at DESC LIMIT %s
        """,
        (limit,),
    )
    out: list[Verdict] = []
    for t in rows:
        v = classify(t)
        apply_verdict(v)
        out.append(v)
    return out


__all__ = ["Verdict", "classify", "apply_verdict", "run_round"]
