"""Post-signup onboarding sequence for the $29/mo dashboard."""
from __future__ import annotations

import httpx

from shared.db import execute, fetch_all
from shared.logging import get_logger

from src import config as _cfg
from src.validators import anti_pillar_check

log = get_logger("bot15.upsell.onboarding")

_RESEND = "https://api.resend.com/emails"


def on_trial_started(streamer_id: str, stripe_sub_id: str) -> None:
    execute(
        """
        INSERT INTO bot15_trials (streamer_id, stripe_sub_id)
        VALUES (%s, %s)
        ON CONFLICT (stripe_sub_id) DO NOTHING
        """,
        (streamer_id, stripe_sub_id),
    )
    _send_welcome(streamer_id)


def on_trial_converted(stripe_sub_id: str) -> None:
    execute(
        "UPDATE bot15_trials SET converted_at = NOW() WHERE stripe_sub_id = %s",
        (stripe_sub_id,),
    )
    execute(
        """
        INSERT INTO bot15_subs (streamer_id, stripe_sub_id, status)
        SELECT streamer_id, stripe_sub_id, 'active' FROM bot15_trials
        WHERE stripe_sub_id = %s
        ON CONFLICT (stripe_sub_id) DO NOTHING
        """,
        (stripe_sub_id,),
    )


def _send_welcome(streamer_id: str) -> None:
    rows = fetch_all(
        "SELECT handle, display_name, contact_email FROM bot15_streamers WHERE id = %s",
        (streamer_id,),
    )
    if not rows or not rows[0].get("contact_email"):
        return
    s = rows[0]
    name = s.get("display_name") or s["handle"]
    body = (
        f"Welcome to the dashboard — {name} is already synced.\n\n"
        f"Daily 9am ET digest will land in {s['contact_email']}. First one tomorrow.\n\n"
        "Any questions, just reply."
    )
    if not anti_pillar_check.pitch_ok(body):
        return
    if _cfg.dry_run() or not _cfg.has_resend():
        log.info("dry_run_welcome", extra={"streamer_id": streamer_id})
        return
    try:
        httpx.post(
            _RESEND,
            headers={"Authorization": f"Bearer {_cfg.get('BOT15_RESEND_API_KEY', required=True)}"},
            json={
                "from": _cfg.pitch_from(),
                "to": [s["contact_email"]],
                "subject": "Your dashboard is live",
                "text": body,
            },
            timeout=30,
        ).raise_for_status()
    except Exception as e:  # noqa: BLE001
        log.warning("welcome_fail", extra={"err": str(e)[:200]})


__all__ = ["on_trial_started", "on_trial_converted"]
