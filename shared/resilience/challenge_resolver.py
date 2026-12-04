"""Gmail IMAP poller: watches `BOT11_CHALLENGE_GMAIL_USER` for 2FA / verify
codes from Instagram, X, LinkedIn. Called by platform wrappers when
error_classifier returns CAPTCHA with an email challenge subtype.

Returns the 6-digit code (or None) within `timeout_s`. Subject-line and
body heuristics are intentionally loose; the platform wrapper re-feeds
whatever we return.
"""
from __future__ import annotations

import email
import imaplib
import re
import time
from typing import Optional

from ..config import get
from ..logging import get_logger

log = get_logger("resilience.challenge")

_CODE_RE = re.compile(r"(?<!\d)(\d{5,6})(?!\d)")
_IMAP_HOST = "imap.gmail.com"


def _login() -> Optional[imaplib.IMAP4_SSL]:
    user = get("BOT11_CHALLENGE_GMAIL_USER")
    pw = get("BOT11_CHALLENGE_GMAIL_APP_PASSWORD")
    if not user or not pw or user.startswith("TODO_"):
        log.info("challenge.gmail.not_configured")
        return None
    try:
        imap = imaplib.IMAP4_SSL(_IMAP_HOST)
        imap.login(user, pw)
        imap.select("INBOX")
        return imap
    except Exception as e:
        log.warning("challenge.gmail.login_failed err=%s", e)
        return None


def wait_for_code(
    *,
    sender_contains: str,
    timeout_s: int = 60,
    poll_interval_s: int = 5,
) -> Optional[str]:
    """Poll INBOX for an unread email whose From matches `sender_contains`,
    extract the first 5-6 digit run, mark it read, return it."""
    imap = _login()
    if imap is None:
        return None

    deadline = time.time() + timeout_s
    try:
        while time.time() < deadline:
            typ, data = imap.search(None, f'(UNSEEN FROM "{sender_contains}")')
            if typ == "OK" and data and data[0]:
                ids = data[0].split()
                for mid in ids[::-1]:  # newest first
                    typ, msg_data = imap.fetch(mid, "(RFC822)")
                    if typ != "OK" or not msg_data or not msg_data[0]:
                        continue
                    raw = msg_data[0][1]
                    msg = email.message_from_bytes(raw)
                    body = _extract_body(msg)
                    m = _CODE_RE.search(body) or _CODE_RE.search(msg.get("Subject", ""))
                    if m:
                        imap.store(mid, "+FLAGS", "\\Seen")
                        return m.group(1)
            time.sleep(poll_interval_s)
        return None
    finally:
        try:
            imap.logout()
        except Exception:
            pass


def _extract_body(msg: "email.message.Message") -> str:  # type: ignore[name-defined]
    if msg.is_multipart():
        parts: list[str] = []
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                try:
                    parts.append(part.get_payload(decode=True).decode(errors="replace"))
                except Exception:
                    pass
        return "\n".join(parts)
    try:
        return msg.get_payload(decode=True).decode(errors="replace")
    except Exception:
        return ""
