"""Dormant-retainer handler.

A retainer with no onboarding response after 14 days = dormant.
Dormant retainers get a win-back email + a pause-or-cancel offer.
"""
from __future__ import annotations

from typing import Any

from shared.db import execute, fetch_all

from ..outreach import email_sender


def find_dormant(days: int = 14) -> list[dict[str, Any]]:
    return fetch_all(
        """
        SELECT o.id, o.client_email, o.service, o.tier
          FROM bot17_orders o
     LEFT JOIN bot17_briefs b ON b.order_id = o.id
         WHERE o.tier = 'retainer'
           AND o.status = 'new'
           AND b.id IS NULL
           AND o.created_at < NOW() - make_interval(days => %s)
        """,
        (days,),
    )


def ping(order_id: int, client_email: str) -> dict[str, Any]:
    text = (
        "Hey — we haven't seen the onboarding form come through yet. If "
        "the retainer isn't a fit anymore, no hard feelings — we can "
        "pause or cancel. Otherwise, the form link is in your welcome email.\n\n"
        "— Studio"
    )
    html = f"<p>{text.replace(chr(10) + chr(10), '</p><p>')}</p>"
    result = email_sender.send(
        to=client_email,
        subject="Quick check-in on your retainer",
        body_html=html,
        body_text=text,
    )
    execute("UPDATE bot17_orders SET status='in_qa' WHERE id=%s AND status='new'", (order_id,))
    return result
