"""Bot 20 budget caps: $0.20/track, $5/pack, $100/month."""
from __future__ import annotations

from datetime import datetime, timezone

from shared.db import execute, fetch_all
from shared.logging import get_logger

log = get_logger("bot20.cost")

TRACK_CENTS = 20       # $0.20
PACK_CENTS = 500       # $5
MONTH_CEILING_CENTS = 10_000  # $100


def _month_start() -> datetime:
    now = datetime.now(tz=timezone.utc)
    return now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)


def month_spend_cents() -> int:
    rows = fetch_all(
        "SELECT COALESCE(SUM(cents),0) AS c FROM bot20_spend_log WHERE spent_at >= %s",
        (_month_start(),),
    )
    return int(rows[0]["c"]) if rows else 0


def can_spend_track() -> bool:
    return month_spend_cents() + TRACK_CENTS <= MONTH_CEILING_CENTS


def can_spend_pack() -> bool:
    return month_spend_cents() + PACK_CENTS <= MONTH_CEILING_CENTS


def record_track(track_id: str) -> None:
    execute(
        "INSERT INTO bot20_spend_log (op_kind, cents, ref_id) VALUES ('track', %s, %s)",
        (TRACK_CENTS, track_id),
    )


def record_pack(pack_id: str) -> None:
    execute(
        "INSERT INTO bot20_spend_log (op_kind, cents, ref_id) VALUES ('pack', %s, %s)",
        (PACK_CENTS, pack_id),
    )


__all__ = [
    "TRACK_CENTS", "PACK_CENTS", "MONTH_CEILING_CENTS",
    "can_spend_track", "can_spend_pack",
    "record_track", "record_pack",
    "month_spend_cents",
]
