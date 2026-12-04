"""Publish a case study page for a viral winner — only with explicit consent."""
from __future__ import annotations

from shared.db import execute, fetch_all
from shared.logging import get_logger

log = get_logger("bot15.viral.case_study")


def record_consent(streamer_id: str, slug: str) -> None:
    execute(
        """
        INSERT INTO bot15_case_studies (streamer_id, landing_slug, consent_at)
        VALUES (%s, %s, NOW())
        ON CONFLICT (landing_slug) DO UPDATE SET consent_at = EXCLUDED.consent_at
        """,
        (streamer_id, slug),
    )


def publish(slug: str) -> bool:
    rows = fetch_all(
        "SELECT streamer_id, consent_at FROM bot15_case_studies WHERE landing_slug = %s",
        (slug,),
    )
    if not rows or rows[0]["consent_at"] is None:
        log.info("no_consent", extra={"slug": slug})
        return False
    execute(
        "UPDATE bot15_case_studies SET published_at = NOW() WHERE landing_slug = %s",
        (slug,),
    )
    return True


__all__ = ["record_consent", "publish"]
