"""Bot-18 Telegram cards.

Callback namespace: b18:*
  b18:ap:<map_id>  approve map (queue for Rockstar upload)
  b18:rj:<map_id>  reject map
  b18:ki:<map_id>  kill map permanently
"""
from __future__ import annotations

import httpx

from shared.config import get
from shared.logging import get_logger

log = get_logger("bot14.notify")


def _url(method: str) -> str:
    return f"https://api.telegram.org/bot{get('TELEGRAM_BOT_TOKEN', required=True)}/{method}"


def _chat() -> str:
    return get("BOT14_TELEGRAM_CHAT_ID") or get("TELEGRAM_CHAT_ID", required=True)  # type: ignore[return-value]


def _escape(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def send_map_card(
    map_id: str,
    *,
    title: str,
    race_type: str,
    region: str,
    vehicle_class: str,
    lap_count: int,
    checkpoint_count: int,
    preview_url: str | None,
    playtest_pred: dict,
) -> int:
    lines = [
        f"<b>[BOT14] Map ready — {_escape(title)}</b>",
        f"{race_type} · {region} · {vehicle_class} · {lap_count}L · {checkpoint_count}cp",
        f"Playtest: {_escape(str(playtest_pred))[:300]}",
    ]
    if preview_url:
        lines.insert(1, f'<a href="{preview_url}">preview</a>')
    buttons = [
        [
            {"text": "✅ Upload to RSC", "callback_data": f"b18:ap:{map_id}"},
            {"text": "❌ Reject", "callback_data": f"b18:rj:{map_id}"},
        ],
        [{"text": "🪦 Kill permanently", "callback_data": f"b18:ki:{map_id}"}],
    ]
    r = httpx.post(
        _url("sendMessage"),
        json={
            "chat_id": _chat(),
            "text": "\n".join(lines),
            "parse_mode": "HTML",
            "reply_markup": {"inline_keyboard": buttons},
            "disable_web_page_preview": False,
        },
        timeout=20,
    )
    r.raise_for_status()
    return (r.json().get("result") or {}).get("message_id", 0)


def notify(msg: str) -> int:
    r = httpx.post(
        _url("sendMessage"),
        json={"chat_id": _chat(), "text": f"[BOT14] {msg}", "parse_mode": "HTML", "disable_web_page_preview": True},
        timeout=20,
    )
    r.raise_for_status()
    return (r.json().get("result") or {}).get("message_id", 0)
