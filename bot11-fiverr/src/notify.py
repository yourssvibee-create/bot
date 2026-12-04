"""Send Bot-14 approval cards to the shared Telegram chat.

Reused across orchestrator (gig candidates), delivery (order drafts), and
distribution (queued posts). Returns the message id so callers can store
it on the row for later edit/delete.
"""
from __future__ import annotations

from typing import Any
from uuid import UUID

import httpx

from shared.config import get
from shared.logging import get_logger

log = get_logger("bot11.notify")


def _url(method: str) -> str:
    return f"https://api.telegram.org/bot{get('TELEGRAM_BOT_TOKEN', required=True)}/{method}"


def _chat() -> str:
    return get("TELEGRAM_CHAT_ID", required=True)  # type: ignore[return-value]


def _send_buttons(text: str, buttons: list[list[dict[str, str]]]) -> dict[str, Any]:
    r = httpx.post(
        _url("sendMessage"),
        json={
            "chat_id": _chat(), "text": text, "parse_mode": "HTML",
            "disable_web_page_preview": True,
            "reply_markup": {"inline_keyboard": buttons},
        },
        timeout=20,
    )
    r.raise_for_status()
    return r.json()


def send_gig_candidate_card(candidate_id: UUID | str, *, title: str, category: str, price: float, reasons: str) -> int:
    body = (
        f"<b>[BOT11] Gig candidate</b>\n"
        f"Category: <code>{category}</code>\n"
        f"Suggested title: {title}\n"
        f"Price: ${price:.0f}\n"
        f"Gate: {reasons}\n"
    )
    r = _send_buttons(
        body,
        [[
            {"text": "✅ Approve", "callback_data": f"b14:ga:{candidate_id}"},
            {"text": "❌ Reject",  "callback_data": f"b14:gr:{candidate_id}"},
        ]],
    )
    return (r.get("result") or {}).get("message_id", 0)


def send_gig_publish_card(gig_id: UUID | str, *, title: str, fiverr_url: str | None) -> int:
    body = (
        f"<b>[BOT11] Gig ready to publish</b>\n"
        f"Title: {title}\n"
        f"Draft URL: {fiverr_url or '(none — publisher used Playwright fallback)'}\n"
        f"Tap Publish only after reviewing the draft on Fiverr."
    )
    r = _send_buttons(
        body,
        [[{"text": "🚀 Publish", "callback_data": f"b14:gp:{gig_id}"}]],
    )
    return (r.get("result") or {}).get("message_id", 0)


def send_order_delivery_card(order_id: UUID | str, *, gig_title: str, preview: str) -> int:
    body = (
        f"<b>[BOT11] Order draft ready</b>\n"
        f"Gig: {gig_title}\n\n"
        f"<pre>{preview[:600]}</pre>"
    )
    r = _send_buttons(
        body,
        [[
            {"text": "✅ Deliver", "callback_data": f"b14:oa:{order_id}"},
            {"text": "🔁 Redraft",  "callback_data": f"b14:or:{order_id}"},
        ]],
    )
    return (r.get("result") or {}).get("message_id", 0)


def send_post_card(post_id: UUID | str, *, platform: str, content: str) -> int:
    body = (
        f"<b>[BOT11] Social post queued</b>\n"
        f"Platform: <code>{platform}</code>\n\n"
        f"<pre>{content[:600]}</pre>"
    )
    r = _send_buttons(
        body,
        [[
            {"text": "✅ Post",   "callback_data": f"b14:pa:{post_id}"},
            {"text": "❌ Reject", "callback_data": f"b14:pr:{post_id}"},
        ]],
    )
    return (r.get("result") or {}).get("message_id", 0)
