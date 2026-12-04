"""Upwork message dispatcher (Playwright-driven; session cookies in env).

Bot 17 does NOT scrape Upwork for freelancers — recruitment is operator-side.
This module only SENDS a message to a known freelancer's Upwork thread
once they're on the bench and assigned.
"""
from __future__ import annotations

import json
from typing import Any

from shared.db import execute, fetch_one

from .. import config


def send_brief(assignment_id: int, brief_text: str, drive_folder: str) -> dict[str, Any]:
    """Send a message to the freelancer's Upwork thread with the brief + drive link.

    Returns {"dry_run": True} when kill-switched or no Upwork cookies.
    The real browser driver lives in workers/ (uses shared.playwright_base);
    this module inserts a work row that worker pulls.
    """
    if config.dry_run() or not config.listing_live():
        return {"dry_run": True}
    if not config.has_upwork():
        return {"skipped": True, "reason": "upwork_cookies_missing"}

    assignment = fetch_one(
        """
        SELECT a.id, a.freelancer_id, a.order_id,
               f.upwork_handle, f.name
          FROM bot17_assignments a
          JOIN bot17_freelancer_bench f ON f.id = a.freelancer_id
         WHERE a.id = %s
        """,
        (assignment_id,),
    )
    if not assignment:
        raise ValueError(f"assignment {assignment_id} not found")

    body = (
        f"Hi {assignment['name']} — new assignment.\n\n"
        f"{brief_text}\n\n"
        f"All assets + the drive we'll deliver into: {drive_folder}\n\n"
        "Reply 'Accept' to confirm, or 'Decline' within 4 hours so we can "
        "reassign. Thanks!"
    )

    # Queue for worker
    execute(
        """
        INSERT INTO shared_upwork_outbound (origin_bot, recipient_handle, message, payload_json, status)
        VALUES (%s, %s, %s, %s, 'queued')
        """,
        ("bot17", assignment["upwork_handle"], body, json.dumps({"assignment_id": assignment_id})),
    )
    execute(
        "UPDATE bot17_assignments SET drive_folder=%s WHERE id=%s",
        (drive_folder, assignment_id),
    )
    return {"queued": True}
