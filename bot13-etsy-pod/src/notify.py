"""Telegram card builders for Bot 13."""
from __future__ import annotations

from shared.telegram import send_approval, send_message, send_with_keyboard


def design_candidate_card(design_id: str, niche: str, angle: str, mockup_urls: list[str]) -> None:
    text = (
        f"<b>Bot 13 design candidate</b>\n"
        f"Niche: <code>{niche}</code> · Angle: <code>{angle}</code>\n"
        f"ID: <code>{design_id}</code>\n\n"
        f"Mockups:\n" + "\n".join(f"• {u}" for u in mockup_urls)
    )
    send_with_keyboard(
        text,
        buttons=[
            [{"text": "Approve", "callback_data": f"b13:da:{design_id}"},
             {"text": "Reject",  "callback_data": f"b13:dr:{design_id}"}],
            [{"text": "Edit prompt", "callback_data": f"b13:de:{design_id}"}],
        ],
    )


def listing_live_card(listing_id: str, etsy_url: str, product_types: list[str]) -> None:
    text = (
        f"<b>Bot 13 listing live</b>\n"
        f"ID: <code>{listing_id}</code>\n"
        f"Products: {', '.join(product_types)}\n"
        f"URL: {etsy_url}"
    )
    send_message(text)


def order_received_card(etsy_order_id: int, total_usd: float, country: str) -> None:
    send_message(
        f"<b>Bot 13 order</b>\n"
        f"Etsy #<code>{etsy_order_id}</code> · {country} · ${total_usd:.2f}"
    )


def printify_dispatched_card(etsy_order_id: int, printify_order_id: str) -> None:
    send_message(
        f"<b>Bot 13 dispatched → Printify</b>\n"
        f"Etsy #<code>{etsy_order_id}</code> → Printify <code>{printify_order_id}</code>"
    )


def rejection_card(design_id: str, reason: str, details: str = "") -> None:
    send_message(
        f"<b>Bot 13 rejected design</b>\n"
        f"ID: <code>{design_id}</code>\nReason: {reason}\n{details}"
    )
