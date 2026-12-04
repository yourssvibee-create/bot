"""Bot 19 budget caps: $0.15/report, $0.25/sequence, $300/month."""
from __future__ import annotations

from datetime import datetime, timezone

from shared.db import execute, fetch_all
from shared.logging import get_logger

log = get_logger("bot19.cost")

REPORT_CENTS = 15          # $0.15
SEQUENCE_CENTS = 25        # $0.25 across 3 touches
TOUCH_CENTS = 9            # ~$0.08 rounded up per touch (3 ≈ $0.27 cap under $0.25)
MONTH_CEILING_CENTS = 30_000


def _month_start() -> datetime:
    now = datetime.now(tz=timezone.utc)
    return now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)


def month_spend_cents() -> int:
    rows = fetch_all(
        "SELECT COALESCE(SUM(cents),0) AS c FROM bot19_spend_log WHERE spent_at >= %s",
        (_month_start(),),
    )
    return int(rows[0]["c"]) if rows else 0


def sequence_spend_cents(streamer_id: str) -> int:
    rows = fetch_all(
        "SELECT COALESCE(SUM(cents),0) AS c FROM bot19_spend_log WHERE ref_id = %s",
        (streamer_id,),
    )
    return int(rows[0]["c"]) if rows else 0


def can_spend_report() -> bool:
    return month_spend_cents() + REPORT_CENTS <= MONTH_CEILING_CENTS


def can_spend_sequence() -> bool:
    return month_spend_cents() + TOUCH_CENTS <= MONTH_CEILING_CENTS


def record_report(streamer_id: str) -> None:
    execute(
        "INSERT INTO bot19_spend_log (op_kind, cents, ref_id) VALUES ('report', %s, %s)",
        (REPORT_CENTS, streamer_id),
    )


def record_touch(streamer_id: str | None = None) -> None:
    execute(
        "INSERT INTO bot19_spend_log (op_kind, cents, ref_id) VALUES ('touch', %s, %s)",
        (TOUCH_CENTS, streamer_id),
    )


__all__ = [
    "REPORT_CENTS", "SEQUENCE_CENTS", "TOUCH_CENTS", "MONTH_CEILING_CENTS",
    "can_spend_report", "can_spend_sequence",
    "record_report", "record_touch",
    "month_spend_cents", "sequence_spend_cents",
]
