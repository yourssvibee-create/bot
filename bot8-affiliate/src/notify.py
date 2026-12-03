"""Bot-8 Telegram approval cards.

Callback namespace: b8:*
  b8:ap:<outreach_id>   approve outbound DM (touch N)
  b8:ar:<outreach_id>   reject outbound DM
  b8:op:<prospect_id>   approve onboarding (send Stripe Connect link)
  b8:or:<prospect_id>   reject onboarding
  b8:pa:<payout_batch>  approve monthly payout batch
  b8:pr:<payout_batch>  reject monthly payout batch

Returns message id so callers can store it on the row for later edit/delete.
"""
from __future__ import annotations

from typing import Any
from uuid import UUID

import httpx

from shared.config import get
from shared.logging import get_logger

log = get_logger("bot8.notify")


def _url(method: str) -> str:
    return f"https://api.telegram.org/bot{get('TELEGRAM_BOT_TOKEN', required=True)}/{method}"


def _chat() -> str:
    return get("BOT8_TELEGRAM_CHAT_ID") or get("TELEGRAM_CHAT_ID", required=True)  # type: ignore[return-value]


def _send_buttons(text: str, buttons: list[list[dict[str, str]]]) -> dict[str, Any]:
    r = httpx.post(
        _url("sendMessage"),
        json={
            "chat_id": _chat(),
            "text": text,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
            "reply_markup": {"inline_keyboard": buttons},
        },
        timeout=20,
    )
    r.raise_for_status()
    return r.json()


def _plain(text: str) -> int:
    r = httpx.post(
        _url("sendMessage"),
        json={"chat_id": _chat(), "text": text, "parse_mode": "HTML", "disable_web_page_preview": True},
        timeout=20,
    )
    r.raise_for_status()
    return (r.json().get("result") or {}).get("message_id", 0)


# ─── Outreach DM approval ───────────────────────────────────────────────
def send_dm_card(
    outreach_id: UUID | str,
    *,
    platform: str,
    handle: str,
    followers: int,
    score: int,
    touch: int,
    message: str,
    profile_url: str,
) -> int:
    body = (
        f"<b>[BOT8] DM draft · touch {touch}</b>\n"
        f"{platform} · <a href=\"{profile_url}\">@{handle}</a>\n"
        f"Followers: {followers:,} · score {score}/100\n\n"
        f"<pre>{_escape(message)}</pre>"
    )
    r = _send_buttons(
        body,
        [[
            {"text": "✅ Send DM", "callback_data": f"b8:ap:{outreach_id}"},
            {"text": "❌ Skip", "callback_data": f"b8:ar:{outreach_id}"},
        ]],
    )
    return (r.get("result") or {}).get("message_id", 0)


# ─── Onboarding approval ────────────────────────────────────────────────
def send_onboard_card(
    prospect_id: UUID | str,
    *,
    platform: str,
    handle: str,
    email: str | None,
    reply_snippet: str,
) -> int:
    body = (
        f"<b>[BOT8] Prospect said YES</b>\n"
        f"{platform} · @{handle}\n"
        f"Email: <code>{email or '(none — will DM for it)'}</code>\n\n"
        f"Reply: <i>{_escape(reply_snippet[:280])}</i>\n\n"
        f"Approve → sends Stripe Connect link + tracking code + welcome kit."
    )
    r = _send_buttons(
        body,
        [[
            {"text": "✅ Onboard", "callback_data": f"b8:op:{prospect_id}"},
            {"text": "❌ Reject", "callback_data": f"b8:or:{prospect_id}"},
        ]],
    )
    return (r.get("result") or {}).get("message_id", 0)


# ─── Monthly payout batch approval ──────────────────────────────────────
def send_payout_batch_card(
    batch_id: UUID | str,
    *,
    period: str,
    total_usd: float,
    affiliate_rows: list[dict[str, Any]],
) -> int:
    lines = [
        f"<b>[BOT8] Monthly payout · {period}</b>",
        f"Total: <b>${total_usd:,.2f}</b> across {len(affiliate_rows)} affiliates",
        "",
    ]
    for r_ in affiliate_rows[:25]:
        lines.append(f"• {r_['email'][:30]:<30} ${float(r_['amount']):>7.2f} ({r_['conversions']} conv)")
    if len(affiliate_rows) > 25:
        lines.append(f"... {len(affiliate_rows) - 25} more")
    r = _send_buttons(
        "\n".join(lines),
        [[
            {"text": "✅ Pay all", "callback_data": f"b8:pa:{batch_id}"},
            {"text": "❌ Hold", "callback_data": f"b8:pr:{batch_id}"},
        ]],
    )
    return (r.get("result") or {}).get("message_id", 0)


# ─── One-way notices ────────────────────────────────────────────────────
def notify(msg: str) -> int:
    return _plain(f"[BOT8] {msg}")


def _escape(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
