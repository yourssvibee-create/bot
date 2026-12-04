"""Fiverr seller API thin client.

Fiverr only exposes selected routes to approved partners. This client
provides the minimal surface — order webhook ingest, delivery push —
and falls back cleanly when the key is still TODO_.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

import httpx

from shared.config import get, is_placeholder
from shared.db import execute
from shared.logging import get_logger

log = get_logger("bot11.fiverr.api")

API_BASE = "https://api.fiverr.com/v1"


def _auth() -> Optional[str]:
    key = get("BOT11_FIVERR_SELLER_API_KEY")
    if not key or is_placeholder(key):
        return None
    return key


def ingest_order_webhook(payload: dict[str, Any]) -> Optional[str]:
    """Called by the webhook receiver for every new Fiverr order. Persists
    to bot11_orders. Returns the internal order id or None if the payload
    is invalid."""
    order_id = payload.get("id") or payload.get("order_id")
    gig_id = payload.get("gig", {}).get("id") or payload.get("gig_id")
    buyer = payload.get("buyer", {}).get("username") or payload.get("buyer_username")
    tier = payload.get("package", {}).get("tier") or payload.get("tier")
    amount = payload.get("amount") or payload.get("price_usd")
    brief = payload.get("buyer_message") or payload.get("brief")

    if not order_id or not gig_id:
        log.warning("order.webhook.missing_fields payload_keys=%s", list(payload.keys()))
        return None

    import json
    execute(
        """
        INSERT INTO bot11_orders (fiverr_order_id, gig_id, buyer_username, tier, amount_usd, status, delivery_payload)
        VALUES (%s, (SELECT id FROM bot11_gigs WHERE fiverr_gig_id = %s), %s, %s, %s, 'received', %s::jsonb)
        ON CONFLICT (fiverr_order_id) DO NOTHING
        """,
        (str(order_id), str(gig_id), buyer, tier, amount, json.dumps({"brief": brief})),
    )
    return str(order_id)


def deliver(order_id: str, *, text: str, attachments: list[str]) -> dict[str, Any]:
    """Push the drafted deliverable back to the buyer via Fiverr's
    deliveries endpoint. Honest return: {ok, status_code, attachments_uploaded}."""
    key = _auth()
    if not key:
        log.info("fiverr.deliver.no_api_key order=%s (manual deliver required)", order_id)
        return {"ok": False, "status_code": 0, "attachments_uploaded": 0, "note": "no_api_key"}
    try:
        uploaded = 0
        for path in attachments:
            with open(path, "rb") as f:
                r = httpx.post(
                    f"{API_BASE}/deliveries/{order_id}/attachments",
                    headers={"Authorization": f"Bearer {key}"},
                    files={"file": (path, f.read())},
                    timeout=120,
                )
            if r.status_code < 400:
                uploaded += 1
        r = httpx.post(
            f"{API_BASE}/deliveries/{order_id}",
            headers={"Authorization": f"Bearer {key}"},
            json={"text": text},
            timeout=60,
        )
        ok = r.status_code < 400
        if ok:
            execute(
                "UPDATE bot11_orders SET status='delivered', delivered_at=NOW() WHERE fiverr_order_id=%s",
                (order_id,),
            )
        return {"ok": ok, "status_code": r.status_code, "attachments_uploaded": uploaded}
    except Exception as e:
        log.warning("fiverr.deliver.exc order=%s err=%s", order_id, e)
        return {"ok": False, "status_code": -1, "attachments_uploaded": 0, "error": str(e)}
