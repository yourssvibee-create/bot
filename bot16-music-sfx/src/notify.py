"""Bot-20 Telegram cards — batch 20-track approval grid.

Callback namespace: b20:*
  b20:ap:<track_id>  approve single track
  b20:rj:<track_id>  reject single track
  b20:aa:<batch_id>  approve entire 20-track batch
  b20:ar:<batch_id>  reject entire batch
"""
from __future__ import annotations

import httpx

from shared.config import get
from shared.logging import get_logger

log = get_logger("bot16.notify")


def _url(method: str) -> str:
    return f"https://api.telegram.org/bot{get('TELEGRAM_BOT_TOKEN', required=True)}/{method}"


def _chat() -> str:
    return get("BOT16_TELEGRAM_CHAT_ID") or get("TELEGRAM_CHAT_ID", required=True)  # type: ignore[return-value]


def _escape(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def send_batch_card(batch_id: str, tracks: list[dict]) -> int:
    header = f"<b>[BOT16] Batch {batch_id[:8]} — {len(tracks)} tracks</b>"
    lines = [header, ""]
    for i, t in enumerate(tracks, 1):
        lines.append(
            f"{i:02d}. <b>{_escape(t.get('title',''))[:60]}</b> · "
            f"{t.get('generator')} · {t.get('bpm','?')}bpm · {t.get('duration_s',0):.1f}s"
        )

    buttons = [[
        {"text": "✅ Approve all", "callback_data": f"b20:aa:{batch_id}"},
        {"text": "❌ Reject all", "callback_data": f"b20:ar:{batch_id}"},
    ]]
    row: list[dict] = []
    for t in tracks:
        row.append({"text": f"✅{t.get('title','?')[:14]}", "callback_data": f"b20:ap:{t['id']}"})
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)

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
        json={"chat_id": _chat(), "text": f"[BOT16] {msg}", "parse_mode": "HTML", "disable_web_page_preview": True},
        timeout=20,
    )
    r.raise_for_status()
    return (r.json().get("result") or {}).get("message_id", 0)
