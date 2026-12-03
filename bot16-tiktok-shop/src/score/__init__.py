"""Score + select phase."""
from __future__ import annotations

from shared.db import execute, fetch_all
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot16.score")


def run() -> dict[str, int]:
    """Score every unscored product, pick top-N for generation queue."""
    from .scorer import score_product

    rows = fetch_all(
        """
        SELECT id, market, title, price, commission_pct, commission_absolute,
               orders_7d, creators_already_pushing
        FROM bot16_products
        WHERE status = 'new' AND score IS NULL
        ORDER BY scraped_at DESC
        LIMIT %s
        """,
        (_cfg.daily_product_limit() * 10,),
    )
    scored = 0
    rejected = 0
    for row in rows:
        try:
            s = score_product(dict(row))
        except Exception as e:  # noqa: BLE001
            log.warning("score %s failed: %s", row["id"], e)
            continue
        scored += 1
        if (
            s < _cfg.min_score_threshold()
            or (row.get("commission_absolute") or 0) < _cfg.min_commission_absolute()
        ):
            execute(
                "UPDATE bot16_products SET score = %s, status = 'rejected' WHERE id = %s",
                (s, row["id"]),
            )
            execute(
                "INSERT INTO bot16_rejected(product_id, reason) VALUES (%s, %s)",
                (row["id"], f"low-score:{s}"),
            )
            rejected += 1
        else:
            execute("UPDATE bot16_products SET score = %s WHERE id = %s", (s, row["id"]))

    queued = execute(
        """
        WITH top_n AS (
          SELECT id FROM bot16_products
          WHERE status = 'new' AND score >= %s
            AND (commission_absolute IS NULL OR commission_absolute >= %s)
          ORDER BY score DESC NULLS LAST, orders_7d DESC NULLS LAST
          LIMIT %s
        )
        UPDATE bot16_products SET status = 'queued', selected_at = NOW()
        WHERE id IN (SELECT id FROM top_n)
        """,
        (_cfg.min_score_threshold(), _cfg.min_commission_absolute(), _cfg.daily_product_limit()),
    )
    queued_n = int(queued or 0)
    log.info("score: scored=%d rejected=%d queued=%d", scored, rejected, queued_n)
    return {"scored": scored, "rejected": rejected, "queued": queued_n}
