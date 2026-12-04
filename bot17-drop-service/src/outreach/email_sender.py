"""Resend email dispatcher for Bot 17 outbound."""
from __future__ import annotations

from typing import Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from .. import config

RESEND_URL = "https://api.resend.com/emails"


def _key() -> str:
    return config.get("RESEND_API_KEY", required=True)  # type: ignore[return-value]


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
def send(
    *,
    to: str,
    subject: str,
    body_html: str,
    body_text: str,
    reply_to: str | None = None,
    from_name: str | None = None,
) -> dict[str, Any]:
    """Send an outbound email via Resend. Honors BOT17_DRY_RUN.

    Returns the Resend response dict, or {"dry_run": True} when kill-switched.
    """
    if config.dry_run() or not config.listing_live():
        return {"dry_run": True, "reason": "listing kill-switch off"}
    agency = from_name or config.agency_name() or "Studio"
    sender = f"{agency} <hello@{config.subdomain()}>"
    payload = {
        "from": sender,
        "to": [to],
        "subject": subject,
        "html": body_html,
        "text": body_text,
    }
    if reply_to:
        payload["reply_to"] = reply_to
    r = httpx.post(
        RESEND_URL,
        headers={"Authorization": f"Bearer {_key()}", "Content-Type": "application/json"},
        json=payload,
        timeout=30,
    )
    r.raise_for_status()
    return r.json()
