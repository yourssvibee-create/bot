"""LinkedIn DM dispatcher — reuses Bot 2's Playwright session (BOT17_LINKEDIN_SESSION_REF).

Rate limit sharing:
  - 50 DMs/day total across Bot 1/8/9/17 (shared via shared.dm_rate_pool)
  - 15/account/day cap per LinkedIn account
"""
from __future__ import annotations

from typing import Any

from shared import dm_rate_pool

from .. import config


def can_send(platform: str = "linkedin") -> tuple[bool, str]:
    """Delegate to shared.dm_rate_pool for the cross-bot cap check."""
    return dm_rate_pool.allowed(platform)


def send(recipient_handle: str, message: str) -> dict[str, Any]:
    """Queue a LinkedIn DM via Bot 2's shared Playwright session.

    Under kill-switch or dry-run, returns {"dry_run": True} without touching
    LinkedIn. Real dispatch is wired to shared.playwright_base in the bot2
    session worker; here we insert a work row the session worker picks up.
    """
    if config.dry_run() or not config.listing_live():
        return {"dry_run": True, "handle": recipient_handle}
    allowed, reason = can_send("linkedin")
    if not allowed:
        return {"skipped": True, "reason": reason}

    # Insert a message request into the shared outbound queue. The Bot 2
    # worker (runs in workers/) picks these up and drives the browser.
    from shared.db import execute

    execute(
        """
        INSERT INTO shared_linkedin_outbound (origin_bot, recipient_handle, message, status)
        VALUES (%s, %s, %s, 'queued')
        """,
        ("bot17", recipient_handle, message),
    )
    return {"queued": True, "handle": recipient_handle}
