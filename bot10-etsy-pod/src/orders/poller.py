"""Poll Etsy receipts since the last cursor, insert into bot10_orders,
then kick dispatcher for any 'received' rows.
"""
from __future__ import annotations

import json
import time

from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger

from src.etsy import client as _etsy
from src.orders import dispatcher
from src import notify

log = get_logger("bot10.orders.poller")

_CURSOR_KEY = "bot10_order_cursor"


def _load_cursor() -> int:
    row = fetch_one("select value from kv_cursor where key = %s", (_CURSOR_KEY,))
    if not row:
        return int(time.time()) - 6 * 3600
    return int(row["value"])


def _save_cursor(ts: int) -> None:
    execute(
        """
        insert into kv_cursor (key, value) values (%s, %s)
        on conflict (key) do update set value = excluded.value
        """,
        (_CURSOR_KEY, str(ts)),
    )


def poll_once() -> dict:
    since = _load_cursor()
    receipts = _etsy.list_recent_receipts(since_epoch=since)
    new_count = 0
    latest = since
    for r in receipts:
        rid = int(r["receipt_id"])
        latest = max(latest, int(r.get("created_timestamp", since)))
        inserted = fetch_one(
            """
            insert into bot10_orders
              (etsy_order_id, buyer_country, total_usd, payload)
            values (%s, %s, %s, %s)
            on conflict (etsy_order_id) do nothing
            returning id
            """,
            (rid, r.get("country_iso"),
             float(r.get("grandtotal", {}).get("amount", 0)) / 100.0,
             json.dumps(r)),
        )
        if inserted:
            new_count += 1
            notify.order_received_card(rid,
                                       float(r.get("grandtotal", {}).get("amount", 0)) / 100.0,
                                       r.get("country_iso") or "?")
    _save_cursor(latest + 1)

    pending = fetch_all(
        "select * from bot10_orders where dispatch_state = 'received' limit 50"
    )
    dispatched = 0
    for o in pending:
        try:
            dispatcher.dispatch(o)
            dispatched += 1
        except Exception as e:
            log.exception("dispatch failed for order %s: %s", o["etsy_order_id"], e)
            execute(
                "update bot10_orders set dispatch_state = 'failed', "
                "failure_reason = %s where id = %s",
                (str(e)[:500], o["id"]),
            )
    return {"new": new_count, "dispatched": dispatched}
