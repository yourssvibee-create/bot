"""Client delivery email + 48h silent-approve timer."""
from __future__ import annotations

import datetime as dt
from typing import Any

from shared.db import execute, fetch_one

from .. import config
from ..outreach import email_sender


def notify(assignment_id: int, drive_link: str) -> dict[str, Any]:
    row = fetch_one(
        """
        SELECT a.order_id, o.client_email, o.service, o.tier
          FROM bot17_assignments a
          JOIN bot17_orders o ON o.id = a.order_id
         WHERE a.id = %s
        """,
        (assignment_id,),
    )
    if not row:
        raise ValueError(f"assignment {assignment_id} not found")
    agency = config.agency_name() or "Studio"
    subject = f"Your {row['service'].replace('_', ' ')} is ready"
    text = (
        f"Hi — {agency} here.\n\n"
        f"Your deliverable is ready: {drive_link}\n\n"
        "Reply within 48h if revisions are needed. Otherwise we'll mark the "
        "order complete.\n\n"
        f"— {agency}"
    )
    html = "<p>" + text.replace("\n\n", "</p><p>").replace("\n", "<br>") + "</p>"
    result = email_sender.send(
        to=row["client_email"],
        subject=subject,
        body_html=html,
        body_text=text,
        reply_to=f"hello@{config.subdomain()}",
        from_name=agency,
    )
    execute(
        """
        INSERT INTO bot17_deliveries (assignment_id, client_drive_link, client_notified_at)
        VALUES (%s, %s, NOW())
        ON CONFLICT (assignment_id) DO UPDATE
          SET client_drive_link = EXCLUDED.client_drive_link,
              client_notified_at = NOW()
        """,
        (assignment_id, drive_link),
    )
    return result


def silent_approve_sweep() -> list[int]:
    """Any delivery with no response 48h after notify → mark as silent_approve."""
    cutoff = dt.datetime.utcnow() - dt.timedelta(hours=48)
    from shared.db import fetch_all

    rows = fetch_all(
        """
        SELECT id, assignment_id
          FROM bot17_deliveries
         WHERE client_notified_at < %s
           AND client_response IS NULL
        """,
        (cutoff,),
    )
    ids = []
    for r in rows:
        execute(
            "UPDATE bot17_deliveries SET client_response='silent_approve', closed_at=NOW() WHERE id=%s",
            (r["id"],),
        )
        execute(
            """
            UPDATE bot17_orders SET status='closed'
             WHERE id = (SELECT order_id FROM bot17_assignments WHERE id=%s)
            """,
            (r["assignment_id"],),
        )
        ids.append(r["assignment_id"])
    return ids
