"""Bot-16 Telegram approval cards.

Callback namespace: b16:*
  b16:pa:<video_id>  approve single video (1-of-3 in batch)
  b16:pr:<video_id>  reject single video
  b16:aa:<product>   approve all 3 videos for a product (batch)
  b16:ar:<product>   reject all 3 videos
  b16:ka:<product>   kill product (no more generation)
"""
from __future__ import annotations

from typing import Any

import httpx

from shared.config import get
from shared.logging import get_logger

log = get_logger("bot12.notify")


def _url(method: str) -> str:
    return f"https://api.telegram.org/bot{get('TELEGRAM_BOT_TOKEN', required=True)}/{method}"


def _chat() -> str:
    return get("BOT12_TELEGRAM_CHAT_ID") or get("TELEGRAM_CHAT_ID", required=True)  # type: ignore[return-value]


def _send_buttons(text: str, buttons: list[list[dict[str, str]]]) -> dict[str, Any]:
    r = httpx.post(
        _url("sendMessage"),
        json={
            "chat_id": _chat(),
            "text": text,
            "parse_mode": "HTML",
            "disable_web_page_preview": False,
            "reply_markup": {"inline_keyboard": buttons},
        },
        timeout=20,
    )
    r.raise_for_status()
    return r.json()


def send_product_batch_card(
    product_id: str,
    *,
    title: str,
    commission_pct: float,
    price: float,
    orders_7d: int,
    cover_url: str,
    videos: list[dict[str, Any]],
) -> int:
    """One card per product covering all 3 angle videos."""
    lines = [
        f"<b>[BOT12] Product + 3 videos</b>",
        f"<a href=\"{cover_url}\">{_escape(title[:80])}</a>",
        f"${price:.2f} · {commission_pct:.0%} commission (${price * commission_pct:.2f}) · "
        f"{orders_7d:,} orders/7d",
        "",
    ]
    for v in videos:
        lines.append(f"• <b>{v['angle']}</b>: {_escape(v.get('hook', '')[:120])}")
    buttons = [
        [
            {"text": "✅ Approve all 3", "callback_data": f"b16:aa:{product_id}"},
            {"text": "❌ Reject all", "callback_data": f"b16:ar:{product_id}"},
        ],
        [{"text": "🪦 Kill product", "callback_data": f"b16:ka:{product_id}"}],
    ]
    # Per-video single approvals
    for v in videos:
        buttons.append([
            {"text": f"✅ {v['angle']}", "callback_data": f"b16:pa:{v['id']}"},
            {"text": f"❌ {v['angle']}", "callback_data": f"b16:pr:{v['id']}"},
        ])
    r = _send_buttons("\n".join(lines), buttons)
    return (r.get("result") or {}).get("message_id", 0)


def notify(msg: str) -> int:
    r = httpx.post(
        _url("sendMessage"),
        json={"chat_id": _chat(), "text": f"[BOT12] {msg}", "parse_mode": "HTML", "disable_web_page_preview": True},
        timeout=20,
    )
    r.raise_for_status()
    return (r.json().get("result") or {}).get("message_id", 0)


def _escape(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
