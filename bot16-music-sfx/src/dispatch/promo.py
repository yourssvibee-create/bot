"""Queue Pinterest + Behance promo pins by reusing Bot-17's Playwright dispatcher.

Imported lazily so the bot runs even if Bot-17 modules aren't on the path.
"""
from __future__ import annotations

from shared.db import execute, fetch_all
from shared.logging import get_logger

log = get_logger("bot16.dispatch.promo")


def schedule_promo_pins(limit: int = 10) -> int:
    rows = fetch_all(
        "SELECT id, title FROM bot16_packs WHERE status = 'published' "
        "AND id NOT IN (SELECT pack_id FROM bot16_promo_posts WHERE pack_id IS NOT NULL) "
        "LIMIT %s",
        (limit,),
    )
    if not rows:
        return 0

    try:
        from bot13_stock_photo.src.dispatch.pinterest import pin as pinterest_pin  # type: ignore
        from bot13_stock_photo.src.dispatch.behance import pin as behance_pin  # type: ignore
    except Exception as e:  # noqa: BLE001
        log.info("bot13 modules unavailable, promo queue pending: %s", e)
        return 0

    pinned = 0
    for r in rows:
        try:
            p_url = pinterest_pin(title=r["title"], source="bot16_pack", ref_id=str(r["id"]))
            execute(
                "INSERT INTO bot16_promo_posts (pack_id, platform, external_url) VALUES (%s, 'pinterest', %s)",
                (r["id"], p_url),
            )
            pinned += 1
        except Exception as e:  # noqa: BLE001
            log.warning("pinterest pin failed %s: %s", r["id"], e)
        try:
            b_url = behance_pin(title=r["title"], source="bot16_pack", ref_id=str(r["id"]))
            execute(
                "INSERT INTO bot16_promo_posts (pack_id, platform, external_url) VALUES (%s, 'behance', %s)",
                (r["id"], b_url),
            )
        except Exception as e:  # noqa: BLE001
            log.warning("behance pin failed %s: %s", r["id"], e)
    return pinned
