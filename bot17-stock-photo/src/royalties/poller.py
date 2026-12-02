"""Royalty poller — daily scrape of sales reports across 4 platforms.

API-side pulls are stubbed (same reason as uploaders — contributor APIs
will be wired once accounts approve). This file owns:
  - the shape of poll_all() so the GHA cron has a stable entrypoint,
  - the Supabase reconciler (idempotent via the (platform, marketplace_id,
    sold_at, royalty_usd) UNIQUE on bot17_sales),
  - the weekly digest card for Telegram.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Iterable

from shared.db import execute, fetch_all
from shared.logging import get_logger

from src import notify

log = get_logger("bot17.royalties.poller")


def poll_all() -> dict[str, int]:
    """Pull yesterday's sales rows from each platform. Returns counts by platform."""
    counts: dict[str, int] = {}
    for platform in ("adobe", "shutterstock", "freepik", "pond5"):
        try:
            rows = _pull(platform)
        except NotImplementedError as e:
            log.info("bot17.royalties.stub", extra={"platform": platform, "msg": str(e)})
            counts[platform] = 0
            continue
        except Exception as e:
            log.warning("bot17.royalties.pull_fail", extra={"platform": platform, "err": str(e)})
            counts[platform] = 0
            continue
        counts[platform] = _reconcile(platform, rows)
    return counts


def weekly_digest() -> None:
    """Sum last 7 days of royalties, surface top sellers, push Telegram digest."""
    since = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
    totals_rows = fetch_all(
        "SELECT platform, COALESCE(SUM(royalty_usd),0) AS usd "
        "FROM bot17_sales WHERE sold_at >= %s GROUP BY platform",
        (since,),
    )
    totals = {r["platform"]: float(r["usd"]) for r in (totals_rows or [])}

    top_rows = fetch_all(
        """
        SELECT s.image_id, i.title, COALESCE(SUM(s.royalty_usd),0) AS usd
        FROM bot17_sales s
        LEFT JOIN bot17_images i ON i.id = s.image_id
        WHERE s.sold_at >= %s
        GROUP BY s.image_id, i.title
        ORDER BY usd DESC
        LIMIT 5
        """,
        (since,),
    )
    top = [(int(r["image_id"] or 0), str(r["title"] or "?"), float(r["usd"])) for r in (top_rows or [])]

    notify.royalty_payout(period="last 7 days", totals=totals, top_sellers=top)


# ─── Per-platform sales pullers (API STUBS) ──────────────────────────────
def _pull(platform: str) -> Iterable[dict]:
    """Return iterable of {marketplace_id, license_type, royalty_usd, sold_at}."""
    raise NotImplementedError(f"{platform} sales API not implemented yet")


def _reconcile(platform: str, rows: Iterable[dict]) -> int:
    """Idempotent upsert via the UNIQUE (platform, marketplace_id, sold_at, royalty_usd)."""
    n = 0
    for r in rows:
        try:
            execute(
                """
                INSERT INTO bot17_sales
                  (upload_id, image_id, platform, marketplace_id, license_type, royalty_usd, sold_at, raw)
                SELECT u.id, u.image_id, %s, %s, %s, %s, %s, %s
                FROM bot17_uploads u
                WHERE u.platform=%s AND u.marketplace_id=%s
                ON CONFLICT (platform, marketplace_id, sold_at, royalty_usd) DO NOTHING
                """,
                (
                    platform, r["marketplace_id"], r.get("license_type"),
                    r["royalty_usd"], r["sold_at"], r.get("raw"),
                    platform, r["marketplace_id"],
                ),
            )
            n += 1
        except Exception as e:
            log.warning("bot17.royalties.row_fail", extra={"platform": platform, "err": str(e)})
    return n
