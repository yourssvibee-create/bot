"""Cross-post a Gumroad pack via Bot 2 when sales ≥ 10. Max 1/month."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from shared.db import execute, fetch_all
from shared.logging import get_logger

log = get_logger("bot20.discovery.bot2")

SALES_THRESHOLD = 10


def _posted_this_month() -> int:
    start = datetime.now(tz=timezone.utc).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    rows = fetch_all(
        "SELECT COUNT(*) AS c FROM bot20_bot2_crossposts WHERE posted_at >= %s", (start,),
    )
    return int(rows[0]["c"]) if rows else 0


def _eligible_pack() -> dict | None:
    rows = fetch_all(
        """
        SELECT p.id, p.title, p.gumroad_url, p.mood, p.use_case
        FROM bot20_packs p
        WHERE p.status = 'live' AND p.sales_count >= %s
          AND NOT EXISTS (
            SELECT 1 FROM bot20_bot2_crossposts c WHERE c.pack_id = p.id
          )
        ORDER BY p.sales_count DESC LIMIT 1
        """,
        (SALES_THRESHOLD,),
    )
    return rows[0] if rows else None


def maybe_queue() -> int:
    if _posted_this_month() >= 1:
        return 0
    pack = _eligible_pack()
    if not pack:
        return 0
    try:
        from shared.research import bot2_queue_post  # type: ignore
    except Exception:
        log.warning("no_bot2_adapter")
        return 0
    queued = 0
    for platform, caption in (
        ("x", _x_caption(pack)),
        ("linkedin", _linkedin_caption(pack)),
    ):
        try:
            bot2_queue_post(platform=platform, text=caption, url=pack["gumroad_url"])
            execute(
                "INSERT INTO bot20_bot2_crossposts (pack_id, platform) VALUES (%s, %s)",
                (pack["id"], platform),
            )
            queued += 1
        except Exception as e:  # noqa: BLE001
            log.warning("bot2_fail", extra={"platform": platform, "err": str(e)[:200]})
    return queued


def _x_caption(pack: dict) -> str:
    return (
        f"We also make these: {pack['use_case']} {pack['mood']} pack, "
        f"10 tracks, royalty-free. {pack['gumroad_url']}"
    )


def _linkedin_caption(pack: dict) -> str:
    return (
        f"If you're producing {pack['use_case']} content and need {pack['mood']} "
        f"background music, this 10-track pack is royalty-free: {pack['gumroad_url']}"
    )


__all__ = ["SALES_THRESHOLD", "maybe_queue"]
