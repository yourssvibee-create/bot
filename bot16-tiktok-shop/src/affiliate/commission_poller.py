"""Poll TTS affiliate dashboard daily for new commission events, reconcile
each to a specific bot16_posts row.
"""
from __future__ import annotations

from typing import Any

import httpx

from shared.config import get
from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import config as _cfg
from src import notify as _notify

log = get_logger("bot16.affiliate.commission")


def poll() -> dict[str, int]:
    events = _fetch_recent_events()
    attributed = 0
    unattributed = 0
    for ev in events:
        if _record_existing(ev["tts_order_id"]):
            continue
        post_id, product_id = _match(ev)
        if post_id is None:
            unattributed += 1
            execute(
                """
                INSERT INTO bot16_commissions
                  (post_id, product_id, tts_order_id, commission_amount, currency, attributed_at)
                VALUES (NULL, NULL, %s, %s, %s, NOW())
                """,
                (ev["tts_order_id"], ev.get("commission_amount"), ev.get("currency")),
            )
            _notify.notify(
                f"⚠ unattributed commission: {ev['tts_order_id']} "
                f"(${ev.get('commission_amount')})"
            )
            continue
        execute(
            """
            INSERT INTO bot16_commissions
              (post_id, product_id, tts_order_id, commission_amount, currency, attributed_at)
            VALUES (%s, %s, %s, %s, %s, NOW())
            """,
            (post_id, product_id, ev["tts_order_id"], ev.get("commission_amount"), ev.get("currency")),
        )
        attributed += 1
    log.info("commission.poll: attributed=%d unattributed=%d", attributed, unattributed)
    return {"attributed": attributed, "unattributed": unattributed}


def _record_existing(tts_order_id: str) -> bool:
    row = fetch_one("SELECT 1 FROM bot16_commissions WHERE tts_order_id = %s", (tts_order_id,))
    return row is not None


def _match(ev: dict[str, Any]) -> tuple[str | None, str | None]:
    """Match a commission event back to the bot16_posts row that drove it.

    TTS events include a `creator_handle` + `product_id` + `clicked_at`
    timestamp. We match on (handle, product_id) among posts that were
    live before clicked_at.
    """
    row = fetch_one(
        """
        SELECT po.id AS post_id, pr.id AS product_id
        FROM bot16_posts po
        JOIN bot16_videos v ON v.id = po.video_id
        JOIN bot16_products pr ON pr.id = v.product_id
        WHERE po.account_handle = %s
          AND pr.tts_product_id = %s
          AND po.posted_at <= %s
        ORDER BY po.posted_at DESC
        LIMIT 1
        """,
        (ev.get("creator_handle"), ev.get("product_id"), ev.get("clicked_at")),
    )
    if not row:
        return None, None
    return str(row["post_id"]), str(row["product_id"])


def _fetch_recent_events() -> list[dict[str, Any]]:
    if not _cfg.has_tts_api():
        return []
    token = get("BOT16_TTS_AFFILIATE_TOKEN")
    shop_id = get("BOT16_TTS_AFFILIATE_SHOP_ID")
    try:
        r = httpx.get(
            "https://affiliate.tiktokshop.com/api/v1/commissions/events",
            headers={"Authorization": f"Bearer {token}"},
            params={"shop_id": shop_id, "since": "24h"},
            timeout=30,
        )
        r.raise_for_status()
        return r.json().get("data", [])
    except Exception as e:  # noqa: BLE001
        log.warning("tts commissions api failed: %s", e)
        return []
