"""F5Bot alert ingester.

Connects to a dedicated inbox via IMAP, pulls unseen F5Bot messages,
parses keyword + platform + URL, writes rows to bot3_f5bot_alerts, and
sends an approval card with a Groq-generated suggested reply.
"""
from __future__ import annotations

import email
import imaplib
import re
from dataclasses import dataclass

from shared.config import get, is_placeholder
from shared.db import execute, fetch_one
from shared.logging import get_logger
from shared.telegram import send_message

from src import config as _cfg

log = get_logger("bot3.f5bot")


@dataclass
class F5Alert:
    keyword: str
    platform: str
    url: str
    external_id: str
    snippet: str


_LINK_RE = re.compile(r"https?://(www\.)?(reddit\.com|news\.ycombinator\.com|x\.com|twitter\.com)/\S+")


def _platform_from_url(url: str) -> str:
    if "reddit.com" in url:
        return "reddit"
    if "news.ycombinator.com" in url:
        return "hackernews"
    return "twitter"


def _external_id(url: str) -> str:
    m = re.search(r"/(\d+)(?:/|$)|/comments/([a-z0-9]+)/", url)
    if m:
        return m.group(1) or m.group(2) or url[-24:]
    return url[-24:]


def _suggest_reply(keyword: str, snippet: str) -> str:
    if is_placeholder(get("GROQ_API_KEY")):
        return (
            f"Just saw your mention of {keyword} — we've been working on something close. "
            "Happy to share if useful. (No sales pitch, just a link.)"
        )
    try:
        from shared.groq_client import complete_json
    except Exception:  # noqa: BLE001
        return f"Interesting point on {keyword} — sent a DM."
    prompt = (
        f"Draft a 2-3 sentence natural reply to this public post that mentions '{keyword}'. "
        "Be helpful first, mention our product only if relevant, no hard sell, no emojis. "
        f"Snippet: {snippet[:400]}. Return JSON {{\"reply\": \"...\"}}."
    )
    try:
        out = complete_json(prompt, max_tokens=300) or {}
        return str(out.get("reply", ""))[:600]
    except Exception as e:  # noqa: BLE001
        log.warning("groq reply suggestion failed: %s", e)
        return f"Saw your mention of {keyword} — thought I'd weigh in."


def ingest_once() -> int:
    if not _cfg.has_f5bot_imap():
        log.info("f5bot IMAP not configured; skip")
        return 0
    host = get("BOT3_F5BOT_IMAP_HOST") or "imap.gmail.com"
    user = get("BOT3_F5BOT_IMAP_USER") or ""
    pw = get("BOT3_F5BOT_IMAP_PASS") or ""
    seen = 0
    try:
        with imaplib.IMAP4_SSL(host) as imap:
            imap.login(user, pw)
            imap.select("INBOX")
            typ, data = imap.search(None, "UNSEEN", "FROM", "f5bot@f5bot.com")
            if typ != "OK":
                return 0
            for num in (data[0] or b"").split():
                typ, msg_data = imap.fetch(num, "(RFC822)")
                if typ != "OK":
                    continue
                msg = email.message_from_bytes(msg_data[0][1])
                body = _extract_body(msg)
                for a in _parse_alerts(body):
                    row = fetch_one(
                        """
                        INSERT INTO bot3_f5bot_alerts (keyword, platform, external_url, external_id, snippet, suggested_reply)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        ON CONFLICT (platform, external_id) DO NOTHING
                        RETURNING id
                        """,
                        (a.keyword, a.platform, a.url, a.external_id, a.snippet,
                         _suggest_reply(a.keyword, a.snippet)),
                    )
                    if not row:
                        continue
                    _send_alert_card(str(row["id"]), a)
                    seen += 1
                imap.store(num, "+FLAGS", "\\Seen")
    except Exception as e:  # noqa: BLE001
        log.warning("imap ingest failed: %s", e)
    log.info("f5bot ingested %d new alerts", seen)
    return seen


def _extract_body(msg) -> str:
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                return part.get_payload(decode=True).decode("utf-8", errors="replace")
    payload = msg.get_payload(decode=True) or b""
    return payload.decode("utf-8", errors="replace") if isinstance(payload, bytes) else str(payload)


def _parse_alerts(body: str) -> list[F5Alert]:
    # F5Bot format: "- "Your keyword" was mentioned by <user> on <platform>: <url>"
    out: list[F5Alert] = []
    for m in re.finditer(r'"([^"]+)".*?https?://\S+', body):
        keyword = m.group(1)
        urlm = _LINK_RE.search(m.group(0))
        if not urlm:
            continue
        url = urlm.group(0)
        plat = _platform_from_url(url)
        out.append(F5Alert(
            keyword=keyword, platform=plat, url=url,
            external_id=_external_id(url),
            snippet=body[max(0, m.start() - 80):m.end() + 80],
        ))
    return out


def _send_alert_card(alert_id: str, a: F5Alert) -> None:
    import httpx
    from shared.config import get

    token = get("TELEGRAM_BOT_TOKEN")
    chat = get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        return
    try:
        httpx.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={
                "chat_id": chat,
                "text": f"[BOT3] F5Bot — '{a.keyword}' on {a.platform}\n{a.url}\nalert_id={alert_id}",
                "reply_markup": {"inline_keyboard": [[
                    {"text": "✅ Reply",  "callback_data": f"b3:fa:{alert_id}"},
                    {"text": "❌ Skip",   "callback_data": f"b3:fr:{alert_id}"},
                ]]},
            },
            timeout=15,
        )
    except Exception as e:  # noqa: BLE001
        log.warning("alert card send failed: %s", e)
