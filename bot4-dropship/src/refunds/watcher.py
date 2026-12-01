"""Refund + dispute ingestion from Stripe webhooks."""
from __future__ import annotations

from typing import Any

from shared.db import execute, fetch_one
from shared.logging import get_logger

log = get_logger("bot4.refunds")


def ingest_stripe_dispute(event: dict[str, Any]) -> None:
    disp = (event.get("data") or {}).get("object") or {}
    pi = disp.get("payment_intent")
    amount = float(disp.get("amount", 0)) / 100.0 if disp.get("amount") else 0.0
    order = fetch_one("SELECT id FROM bot4_orders WHERE stripe_payment_intent = %s", (pi,))
    if not order:
        log.warning("dispute for unknown payment_intent=%s", pi)
        return
    execute(
        """
        INSERT INTO bot4_refunds (order_id, kind, amount_usd, reason, stripe_dispute_id, status)
        VALUES (%s, 'dispute', %s, %s, %s, 'open')
        """,
        (order["id"], amount, disp.get("reason") or "", disp.get("id")),
    )
    execute("UPDATE bot4_orders SET status = 'disputed' WHERE id = %s", (order["id"],))


def ingest_refund(event: dict[str, Any]) -> None:
    ref = (event.get("data") or {}).get("object") or {}
    pi = ref.get("payment_intent")
    amount = float(ref.get("amount", 0)) / 100.0 if ref.get("amount") else 0.0
    order = fetch_one("SELECT id FROM bot4_orders WHERE stripe_payment_intent = %s", (pi,))
    if not order:
        return
    execute(
        """
        INSERT INTO bot4_refunds (order_id, kind, amount_usd, reason, status)
        VALUES (%s, 'refund', %s, %s, 'resolved')
        """,
        (order["id"], amount, ref.get("reason") or ""),
    )
    execute("UPDATE bot4_orders SET status = 'refunded' WHERE id = %s", (order["id"],))
