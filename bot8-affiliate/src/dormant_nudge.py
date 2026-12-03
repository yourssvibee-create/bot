"""Mark dormant affiliates + send a one-shot re-activation email."""
from __future__ import annotations

from shared.db import execute, fetch_all
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot8.dormant")


def run() -> dict[str, int]:
    days = _cfg.dormant_days_threshold()
    # Mark newly-dormant.
    newly_dormant = fetch_all(
        """
        WITH stale AS (
          SELECT a.id, a.email
          FROM bot8_affiliates a
          WHERE a.status = 'active'
            AND a.onboarded_at < NOW() - make_interval(days => %s)
            AND NOT EXISTS (
              SELECT 1 FROM bot8_conversions c
              WHERE c.affiliate_id = a.id
                AND c.converted_at > NOW() - make_interval(days => %s)
            )
        )
        UPDATE bot8_affiliates SET status = 'dormant'
        WHERE id IN (SELECT id FROM stale)
        RETURNING id, email
        """,
        (days, days),
    )
    _nudge(newly_dormant)
    log.info("dormant nudge: flagged=%d", len(newly_dormant))
    return {"flagged": len(newly_dormant)}


def _nudge(rows):
    try:
        from shared.email import send  # type: ignore[import-not-found]
    except Exception:  # noqa: BLE001
        return
    for r in rows:
        body = (
            "Noticed no referrals in the last month — totally normal, but I wanted "
            "to check if there's anything that would make this easier for you. "
            "Reply with 'assets' and I'll send a fresh batch of posts you can "
            "copy-paste in 2 minutes. — Ominvo Partners"
        )
        try:
            send(to=r["email"], subject="Quick check-in from Ominvo Partners",
                 markdown=body, from_name="Ominvo Partners")
        except Exception:  # noqa: BLE001
            continue
