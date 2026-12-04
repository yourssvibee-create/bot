"""Bot 19 winner / viral / loser lifecycle.

Baseline: 50 pitches/day baseline.
Winner: report downloaded + 1+ dashboard trial started → extended nurture.
Viral: streamer >50k followers signs up + shouts out → feature case study.
Loser: no open after 3 touches → 90-day quiet period.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from shared.db import execute, fetch_all
from shared.logging import get_logger

log = get_logger("bot19.scheduler.lifecycle")

VIRAL_FOLLOWERS = 50_000
LOSER_COLD_DAYS = 90


@dataclass(frozen=True)
class Verdict:
    streamer_id: str
    stage: str  # 'baseline'|'winner'|'viral'|'loser'
    reason: str


def _touches_done(streamer_id: str) -> int:
    rows = fetch_all(
        "SELECT COALESCE(MAX(touch_no),0) AS n FROM bot19_pitch_touches WHERE streamer_id = %s",
        (streamer_id,),
    )
    return int(rows[0]["n"]) if rows else 0


def _report_opened(streamer_id: str) -> bool:
    rows = fetch_all(
        "SELECT 1 FROM bot19_reports WHERE streamer_id = %s AND opened_at IS NOT NULL LIMIT 1",
        (streamer_id,),
    )
    return bool(rows)


def _has_trial(streamer_id: str) -> bool:
    rows = fetch_all(
        "SELECT 1 FROM bot19_trials WHERE streamer_id = %s LIMIT 1", (streamer_id,)
    )
    return bool(rows)


def _has_sub(streamer_id: str) -> bool:
    rows = fetch_all(
        "SELECT 1 FROM bot19_subs WHERE streamer_id = %s AND status = 'active' LIMIT 1",
        (streamer_id,),
    )
    return bool(rows)


def classify(streamer: dict) -> Verdict:
    sid = str(streamer["id"])
    followers = int(streamer.get("followers") or 0)
    if _has_sub(sid) and followers >= VIRAL_FOLLOWERS:
        return Verdict(sid, "viral", f"active_sub & followers={followers}")
    if _report_opened(sid) and _has_trial(sid):
        return Verdict(sid, "winner", "opened+trial")
    if _touches_done(sid) >= 3 and not _report_opened(sid):
        return Verdict(sid, "loser", "3 touches no open")
    return Verdict(sid, "baseline", "in-flight")


def apply_verdict(v: Verdict) -> None:
    if v.stage == "loser":
        cold_until = datetime.now(tz=timezone.utc) + timedelta(days=LOSER_COLD_DAYS)
        execute(
            "UPDATE bot19_streamers SET last_pitched_at = %s WHERE id = %s",
            (cold_until, v.streamer_id),
        )


def run_round(limit: int = 200) -> list[Verdict]:
    rows = fetch_all(
        "SELECT id, followers FROM bot19_streamers ORDER BY last_pitched_at NULLS FIRST LIMIT %s",
        (limit,),
    )
    out: list[Verdict] = []
    for s in rows:
        v = classify(s)
        apply_verdict(v)
        out.append(v)
    return out


__all__ = ["Verdict", "classify", "apply_verdict", "run_round"]
