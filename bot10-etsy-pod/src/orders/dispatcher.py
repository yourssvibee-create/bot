"""Dispatch an Etsy receipt to Printify for fulfillment."""
from __future__ import annotations

from typing import Any

from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import notify
from src.printify import client as _printify

log = get_logger("bot10.orders.dispatcher")


def dispatch(order_row: dict[str, Any]) -> str:
    payload = order_row.get("payload") or {}
    etsy_order_id = order_row["etsy_order_id"]
    listing_match = fetch_one(
        "select id, printify_product_ids from bot10_listings where etsy_listing_id = %s",
        (order_row.get("etsy_listing_id"),),
    )
    line_items: list[dict[str, Any]] = []
    for ti in payload.get("transactions", []):
        line_items.append({
            "product_id": None,  # resolve from listing_match
            "variant_id": ti.get("variation_id"),
            "quantity": ti.get("quantity", 1),
        })
    addr = payload.get("shipping_address") or {}
    printify_payload = {
        "external_id": f"etsy-{etsy_order_id}",
        "label": f"Etsy order {etsy_order_id}",
        "line_items": line_items,
        "shipping_method": 1,
        "send_shipping_notification": True,
        "address_to": {
            "first_name": addr.get("first_line") or "",
            "last_name": "",
            "email": payload.get("buyer_email", ""),
            "phone": addr.get("phone", ""),
            "country": addr.get("country_iso", "US"),
            "region": addr.get("state", ""),
            "address1": addr.get("first_line", ""),
            "address2": addr.get("second_line", ""),
            "city": addr.get("city", ""),
            "zip": addr.get("zip", ""),
        },
    }

    resp = _printify.dispatch_order(printify_payload)
    printify_order_id = str(resp.get("id") or resp.get("order_id"))
    execute(
        """
        update bot10_orders
           set printify_order_id = %s, dispatch_state = 'dispatched',
               dispatched_at = now()
         where id = %s
        """,
        (printify_order_id, order_row["id"]),
    )
    notify.printify_dispatched_card(etsy_order_id, printify_order_id)
    log.info("dispatched etsy #%s → printify %s", etsy_order_id, printify_order_id)
    return printify_order_id
