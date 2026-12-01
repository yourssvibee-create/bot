"""Inbound webhooks: Shopify order/created + Stripe payment_intent.succeeded.

Both are idempotent on their external id. On first sight of an order we
persist to bot4_orders and fire a Telegram approval card (b4:oa / b4:or).
"""
from __future__ import annotations

from typing import Any

from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot4.orders.webhook")


def handle_shopify_order(payload: dict[str, Any]) -> str | None:
    """Idempotent on shopify_order_id. Returns bot4_orders.id."""
    sid = str(payload.get("id"))
    email = payload.get("email") or (payload.get("customer") or {}).get("email")
    country = (payload.get("shipping_address") or {}).get("country_code")
    amount = float(payload.get("total_price") or 0)
    shopify_pid = str(((payload.get("line_items") or [{}])[0]).get("product_id") or "")
    product_row = fetch_one("SELECT id FROM bot4_products WHERE shopify_product_id = %s", (shopify_pid,))
    product_id = str(product_row["id"]) if product_row else None

    row = fetch_one(
        """
        INSERT INTO bot4_orders
          (product_id, shopify_order_id, customer_email, customer_country, shipping_address,
           amount_usd, status)
        VALUES (%s, %s, %s, %s, %s::jsonb, %s, 'awaiting_approval')
        ON CONFLICT (shopify_order_id) DO NOTHING
        RETURNING id
        """,
        (product_id, sid, email, country, payload.get("shipping_address") or {}, amount),
    )
    if not row:
        log.info("order %s already seen", sid)
        return None
    order_id = str(row["id"])
    _send_order_card(order_id, email or "?", country or "?", amount)
    return order_id


def handle_stripe_event(event: dict[str, Any]) -> None:
    kind = event.get("type")
    if kind != "payment_intent.succeeded":
        return
    pi = (event.get("data") or {}).get("object") or {}
    pid = str(pi.get("id", ""))
    execute(
        "UPDATE bot4_orders SET stripe_payment_intent = %s WHERE stripe_payment_intent IS NULL AND shopify_order_id = %s",
        (pid, pi.get("metadata", {}).get("shopify_order_id", "")),
    )


def _send_order_card(order_id: str, email: str, country: str, amount: float) -> None:
    import httpx
    from shared.config import get

    token = get("TELEGRAM_BOT_TOKEN")
    chat = get("BOT4_TELEGRAM_CHAT_ID") or get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        return
    httpx.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={
            "chat_id": chat,
            "text": f"[BOT4] Order ${amount:.2f} — {country} — {email[:40]}\norder_id={order_id}",
            "reply_markup": {"inline_keyboard": [[
                {"text": "✅ Approve dispatch", "callback_data": f"b4:oa:{order_id}"},
                {"text": "❌ Hold",             "callback_data": f"b4:or:{order_id}"},
            ]]},
        },
        timeout=15,
    )
