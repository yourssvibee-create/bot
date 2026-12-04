"""Baseline → winner → viral (REPLACES winner).

Rules per Bot 13 pattern:
  * Winner: 1–2 shoutouts within 14d → generate 3 variants, extend pitch list.
  * Viral: 5+ shoutouts OR one streamer ≥100k concurrent viewers →
      REPLACES winner; triggers full campaign (10 variants, 20 subreddit
      posts across 30d, 5 TikTok shoutout montages, Gumroad pack).
  * Loser: 0 shoutouts in 30d AND <100 Social Club downloads → archive,
      mark personality-angle cold in bot14_angle_performance.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from shared.db import execute, fetch_all
from shared.logging import get_logger

log = get_logger("bot14.scheduler.lifecycle")

VIRAL_SHOUTOUTS = 5
VIRAL_CCV = 100_000
WINNER_SHOUTOUTS_MIN = 1
WINNER_WINDOW_DAYS = 14
LOSER_WINDOW_DAYS = 30
LOSER_DL_THRESHOLD = 100


@dataclass(frozen=True)
class Verdict:
    map_id: str
    stage: str  # 'baseline' | 'winner' | 'viral' | 'loser'
    reason: str


def _shoutouts(map_id: str, within_days: int | None = None) -> list[dict]:
    if within_days is None:
        q = "SELECT concurrent_viewers FROM bot14_shoutouts WHERE map_id = %s"
        args: tuple = (map_id,)
    else:
        q = ("SELECT concurrent_viewers FROM bot14_shoutouts "
             "WHERE map_id = %s AND detected_at >= %s")
        args = (map_id, datetime.now(tz=timezone.utc) - timedelta(days=within_days))
    return fetch_all(q, args)


def classify(map_row: dict) -> Verdict:
    mid = str(map_row["id"])
    uploaded = map_row.get("uploaded_at")
    now = datetime.now(tz=timezone.utc)

    so_all = _shoutouts(mid)
    peak = max((s.get("concurrent_viewers") or 0 for s in so_all), default=0)
    if len(so_all) >= VIRAL_SHOUTOUTS or peak >= VIRAL_CCV:
        return Verdict(mid, "viral",
                       f"shoutouts={len(so_all)} peak_ccv={peak}")

    so_window = _shoutouts(mid, within_days=WINNER_WINDOW_DAYS)
    if len(so_window) >= WINNER_SHOUTOUTS_MIN:
        return Verdict(mid, "winner",
                       f"shoutouts_14d={len(so_window)}")

    if uploaded and uploaded < now - timedelta(days=LOSER_WINDOW_DAYS):
        downloads = int(map_row.get("rsc_downloads") or 0)
        if not so_all and downloads < LOSER_DL_THRESHOLD:
            return Verdict(mid, "loser",
                           f"no_shoutouts_30d downloads={downloads}")
    return Verdict(mid, "baseline", "within window")


def apply_verdict(verdict: Verdict, map_row: dict) -> None:
    if verdict.stage == "loser":
        execute(
            "UPDATE bot14_maps SET status = 'failed' WHERE id = %s AND status != 'failed'",
            (verdict.map_id,),
        )
        execute(
            """
            INSERT INTO bot14_angle_performance (personality, region, cold_at)
            VALUES (%s, %s, NOW())
            ON CONFLICT (personality, region) DO UPDATE SET cold_at = NOW()
            """,
            (map_row.get("race_type", "unknown"), map_row.get("region", "unknown")),
        )
        log.info("archived_loser", extra={"map_id": verdict.map_id})
    elif verdict.stage == "viral":
        # Spin-up signal: downstream generator reads angle_performance+bot14_maps
        execute(
            """
            INSERT INTO bot14_angle_performance (personality, region, shoutouts)
            VALUES (%s, %s, 1)
            ON CONFLICT (personality, region)
            DO UPDATE SET shoutouts = bot14_angle_performance.shoutouts + 1,
                          cold_at = NULL, updated_at = NOW()
            """,
            (map_row.get("race_type", "unknown"), map_row.get("region", "unknown")),
        )
        log.info("viral_spinup", extra={"map_id": verdict.map_id})


def run_round(limit: int = 50) -> list[Verdict]:
    maps = fetch_all(
        """
        SELECT id, race_type, region, uploaded_at,
               COALESCE((playtest_pred->>'rsc_downloads')::INT, 0) AS rsc_downloads
        FROM bot14_maps
        WHERE status IN ('uploaded','failed')
        ORDER BY uploaded_at DESC NULLS LAST LIMIT %s
        """,
        (limit,),
    )
    verdicts: list[Verdict] = []
    for m in maps:
        v = classify(m)
        apply_verdict(v, m)
        verdicts.append(v)
    return verdicts


__all__ = ["Verdict", "classify", "apply_verdict", "run_round"]
