"""Stripe webhook handler for Bot 17.

Mounted as a Vercel serverless route at `videoagency.ominvo.com/api/stripe-webhook`.
The frontend repo wires the route; this module does the signature-verified
parsing, the DB insert, and the Telegram approval card.
"""
from __future__ import annotations

from typing import Any

import stripe

from shared.db import execute, fetch_one

from .. import config, notify


def _secret() -> str:
    return config.get("BOT17_STRIPE_WEBHOOK_SECRET", required=True)  # type: ignore[return-value]


def _classify_price(price_id: str) -> tuple[str, str]:
    ids = config.stripe_price_ids()
    rev = {v: k for k, v in ids.items()}
    tag = rev.get(price_id, "")
    if tag.startswith("video_"):
        return "video_editing", tag.split("_", 1)[1]
    if tag.startswith("ugc_"):
        return "ugc", tag.split("_", 1)[1]
    return "unknown", "unknown"


def handle(raw_body: bytes, stripe_sig: str) -> dict[str, Any]:
    """Verify + persist + notify. Idempotent on stripe_payment_id."""
    if not config.listing_live():
        return {"skipped": True, "reason": "listing_not_live"}
    event = stripe.Webhook.construct_event(raw_body, stripe_sig, _secret())
    if event["type"] not in ("checkout.session.completed", "invoice.paid"):
        return {"skipped": True, "reason": f"event_type={event['type']}"}

    obj = event["data"]["object"]
    payment_id = obj.get("payment_intent") or obj.get("id")
    client_email = obj.get("customer_email") or obj.get("customer_details", {}).get("email")
    amount_cents = obj.get("amount_total") or obj.get("amount_paid") or 0
    currency = obj.get("currency") or "usd"
    # Line items may carry the price id
    line_items = obj.get("display_items") or (obj.get("lines", {}) or {}).get("data") or []
    price_id = ""
    for li in line_items:
        price_id = li.get("price", {}).get("id") if isinstance(li.get("price"), dict) else li.get("price") or ""
        if price_id:
            break
    service, tier = _classify_price(price_id or "")

    existing = fetch_one("SELECT id FROM bot17_orders WHERE stripe_payment_id=%s", (payment_id,))
    if existing:
        return {"skipped": True, "reason": "duplicate", "order_id": existing["id"]}

    row = fetch_one(
        """
        INSERT INTO bot17_orders
            (stripe_payment_id, stripe_customer_id, client_email, service, tier, amount_cents, currency)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING id
        """,
        (
            payment_id,
            obj.get("customer"),
            client_email,
            service,
            tier,
            amount_cents,
            currency,
        ),
    )
    order_id = row["id"]
    card = notify.order_card(
        order_id=order_id,
        service=service,
        tier=tier,
        amount_usd=amount_cents // 100,
        email=client_email or "unknown",
    )
    if card.get("result", {}).get("message_id"):
        execute(
            "UPDATE bot17_orders SET telegram_card_id=%s WHERE id=%s",
            (card["result"]["message_id"], order_id),
        )
    return {"ok": True, "order_id": order_id}
