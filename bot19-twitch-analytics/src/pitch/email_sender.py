"""Resend email dispatch with PDF attachment."""
from __future__ import annotations

import base64
from pathlib import Path
from typing import Any

import httpx

from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import config as _cfg, notify

log = get_logger("bot19.pitch.email")

_RESEND = "https://api.resend.com/emails"


def send_email_pitch(report_id: str) -> bool:
    if not _cfg.pitch_live():
        log.info("pitch_live=false; skipping %s", report_id)
        return False
    if not _cfg.has_resend():
        log.warning("resend key missing")
        return False

    row = fetch_one(
        """
        SELECT r.id AS rid, r.pdf_path, r.pitch_draft, s.id AS sid, s.email, s.display_name
        FROM bot19_reports r
        JOIN bot19_streamers s ON s.id = r.streamer_id
        WHERE r.id = %s AND r.status = 'approved'
        """,
        (report_id,),
    )
    if not row or not row.get("email"):
        log.info("no email for report %s", report_id)
        return False

    attachment = _attach(row["pdf_path"])
    body = {
        "from": _cfg.pitch_from(),
        "to": [row["email"]],
        "subject": f"{row.get('display_name') or 'Streamer'} — your free growth report",
        "text": row.get("pitch_draft") or "",
        "attachments": [attachment] if attachment else [],
    }
    r = httpx.post(
        _RESEND,
        headers={"Authorization": f"Bearer {_cfg.get('BOT19_RESEND_API_KEY', required=True)}"},
        json=body,
        timeout=30,
    )
    if r.status_code >= 400:
        log.error("resend failed %s: %s", r.status_code, r.text[:400])
        return False

    provider_id = (r.json() or {}).get("id")
    execute(
        """
        INSERT INTO bot19_pitches (streamer_id, report_id, channel, provider_id)
        VALUES (%s, %s, 'email', %s)
        """,
        (row["sid"], row["rid"], provider_id),
    )
    execute(
        "UPDATE bot19_reports SET status = 'sent' WHERE id = %s",
        (report_id,),
    )
    execute(
        "UPDATE bot19_streamers SET status = 'pitched' WHERE id = %s AND status IN ('new','enriched')",
        (row["sid"],),
    )
    notify.notify(f"📧 email sent → {row.get('display_name')} ({row['email']})")
    return True


def _attach(pdf_path: str | None) -> dict[str, Any] | None:
    if not pdf_path:
        return None
    p = Path(pdf_path)
    if not p.exists():
        return None
    data = base64.b64encode(p.read_bytes()).decode()
    return {"filename": p.name, "content": data, "content_type": "application/pdf"}
