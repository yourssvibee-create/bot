"""Supplier dispatch — walks the fallback chain if primary rejects."""
from __future__ import annotations

from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger

from src import config as _cfg
from src.suppliers import cj

log = get_logger("bot4.orders.dispatch")


def dispatch_order(order_id: str) -> dict:
    row = fetch_one(
        """
        SELECT o.id, o.shipping_address, p.id AS product_id
        FROM bot4_orders o JOIN bot4_products p ON p.id = o.product_id
        WHERE o.id = %s
        """,
        (order_id,),
    )
    if not row:
        return {"error": "order not found"}
    ladder = fetch_all(
        "SELECT provider, provider_product_id FROM bot4_suppliers WHERE product_id = %s ORDER BY preference",
        (row["product_id"],),
    )
    if not _cfg.auto_dispatch_enabled():
        log.info("[DRY] dispatch order=%s ladder=%s", order_id, [r["provider"] for r in ladder])
        execute(
            "UPDATE bot4_orders SET status = 'approved', approved_at = NOW() WHERE id = %s",
            (order_id,),
        )
        return {"dry_run": True}

    for sup in ladder:
        try:
            if sup["provider"] == "cj":
                resp = cj.dispatch_order(sup["provider_product_id"], "default", row["shipping_address"])
                execute(
                    """
                    UPDATE bot4_orders SET status = 'dispatched', supplier_provider = %s,
                      supplier_order_id = %s, dispatched_at = NOW() WHERE id = %s
                    """,
                    ("cj", str(resp.get("data", {}).get("orderId", "")), order_id),
                )
                return resp
        except Exception as e:  # noqa: BLE001
            log.warning("dispatch %s failed: %s", sup["provider"], e)
    execute(
        "UPDATE bot4_orders SET status = 'disputed', failure_reason = 'all suppliers failed' WHERE id = %s",
        (order_id,),
    )
    return {"error": "all suppliers failed"}
