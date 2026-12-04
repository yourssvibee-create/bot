"""Bot 18 spend caps.

  * $0.05 per pitch
  * $15 per map lifetime
  * $200 / month ceiling
"""
from __future__ import annotations

from datetime import datetime, timezone

from shared.db import execute, fetch_all
from shared.logging import get_logger

log = get_logger("bot14.cost")

PITCH_CENTS = 5       # $0.05
MAP_LIFETIME_CENTS = 1500   # $15.00
MONTH_CEILING_CENTS = 20_000  # $200


def _month_bounds():
    now = datetime.now(tz=timezone.utc)
    start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    return start


def month_spend_cents() -> int:
    rows = fetch_all(
        "SELECT COALESCE(SUM(cents),0) AS c FROM bot14_spend_log WHERE spent_at >= %s",
        (_month_bounds(),),
    )
    return int(rows[0]["c"]) if rows else 0


def map_spend_cents(map_id: str) -> int:
    rows = fetch_all(
        "SELECT COALESCE(SUM(cents),0) AS c FROM bot14_spend_log WHERE ref_id = %s",
        (map_id,),
    )
    return int(rows[0]["c"]) if rows else 0


def can_spend_pitch() -> bool:
    return month_spend_cents() + PITCH_CENTS <= MONTH_CEILING_CENTS


def can_spend_on_map(map_id: str, extra_cents: int) -> bool:
    if map_spend_cents(map_id) + extra_cents > MAP_LIFETIME_CENTS:
        log.info("map_cap_hit", extra={"map_id": map_id})
        return False
    return month_spend_cents() + extra_cents <= MONTH_CEILING_CENTS


def record_pitch(ref_id: str | None = None) -> None:
    execute(
        "INSERT INTO bot14_spend_log (op_kind, cents, ref_id) VALUES ('pitch', %s, %s)",
        (PITCH_CENTS, ref_id),
    )


def record_op(kind: str, cents: int, ref_id: str | None = None) -> None:
    execute(
        "INSERT INTO bot14_spend_log (op_kind, cents, ref_id) VALUES (%s, %s, %s)",
        (kind, cents, ref_id),
    )


__all__ = [
    "PITCH_CENTS", "MAP_LIFETIME_CENTS", "MONTH_CEILING_CENTS",
    "can_spend_pitch", "can_spend_on_map",
    "record_pitch", "record_op",
    "month_spend_cents", "map_spend_cents",
]
