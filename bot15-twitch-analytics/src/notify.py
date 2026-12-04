"""Bot-19 Telegram approval cards.

Callback namespace: b19:*
  b19:ap:<report_id>  approve pitch (send email/DM)
  b19:rj:<report_id>  reject pitch
  b19:ki:<streamer>   kill streamer (never pitch again)
"""
from __future__ import annotations

from typing import Any

import httpx

from shared.config import get
from shared.logging import get_logger

log = get_logger("bot15.notify")


def _url(method: str) -> str:
    return f"https://api.telegram.org/bot{get('TELEGRAM_BOT_TOKEN', required=True)}/{method}"


def _chat() -> str:
    return get("BOT15_TELEGRAM_CHAT_ID") or get("TELEGRAM_CHAT_ID", required=True)  # type: ignore[return-value]


def _escape(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def send_pitch_card(
    report_id: str,
    streamer_id: str,
    *,
    display_name: str,
    followers: int,
    avg_viewers: float,
    growth_30d: int,
    top_game: str,
    pitch_draft: str,
    channel: str,
) -> int:
    lines = [
        f"<b>[BOT15] Pitch ready — {_escape(display_name)}</b>",
        f"{followers:,} followers · {avg_viewers:,.0f} avg viewers · {growth_30d:+,} 30d",
        f"Top game: {_escape(top_game)}",
        f"Channel: <b>{channel}</b>",
        "",
        f"<i>{_escape(pitch_draft[:600])}</i>",
    ]
    buttons = [
        [
            {"text": "✅ Send pitch", "callback_data": f"b19:ap:{report_id}"},
            {"text": "❌ Reject", "callback_data": f"b19:rj:{report_id}"},
        ],
        [{"text": "🪦 Never pitch", "callback_data": f"b19:ki:{streamer_id}"}],
    ]
    r = httpx.post(
        _url("sendMessage"),
        json={
            "chat_id": _chat(),
            "text": "\n".join(lines),
            "parse_mode": "HTML",
            "reply_markup": {"inline_keyboard": buttons},
        },
        timeout=20,
    )
    r.raise_for_status()
    return (r.json().get("result") or {}).get("message_id", 0)


def notify(msg: str) -> int:
    r = httpx.post(
        _url("sendMessage"),
        json={"chat_id": _chat(), "text": f"[BOT15] {msg}", "parse_mode": "HTML", "disable_web_page_preview": True},
        timeout=20,
    )
    r.raise_for_status()
    return (r.json().get("result") or {}).get("message_id", 0)
