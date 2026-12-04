"""Stripe recurring sub helpers.

The Next.js dashboard at streamanalytics.ominvo.com actually mounts Checkout;
this module creates sessions for pitch replies and polls active subs for MRR.
"""
from __future__ import annotations

from typing import Any

from shared.db import execute, fetch_one, fetch_all
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot15.subscribe")

_SUPPORTED_STATUSES = {"active", "past_due", "canceled", "trialing"}


def _stripe():
    import stripe
    stripe.api_key = _cfg.get("BOT15_STRIPE_SECRET", required=True)
    return stripe


def create_checkout_session(streamer_id: str, customer_email: str) -> str:
    if not _cfg.has_stripe():
        raise RuntimeError("stripe key missing")
    stripe = _stripe()
    session = stripe.checkout.Session.create(
        mode="subscription",
        line_items=[{"price": _cfg.stripe_price_id(), "quantity": 1}],
        customer_email=customer_email,
        metadata={"bot15_streamer_id": streamer_id},
        success_url=f"{_cfg.dashboard_url()}/welcome?sid={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{_cfg.dashboard_url()}/declined",
        allow_promotion_codes=True,
    )
    return session.url  # type: ignore[no-any-return]


def reconcile_subscriptions() -> dict[str, int]:
    """Pull every active sub from Stripe and reconcile the local view."""
    if not _cfg.has_stripe():
        log.info("stripe missing; skipping reconcile")
        return {"synced": 0}
    stripe = _stripe()
    synced = 0
    canceled = 0

    for sub in stripe.Subscription.list(status="all", limit=100).auto_paging_iter():
        meta = (sub.get("metadata") or {})
        sid = meta.get("bot15_streamer_id")
        if not sid:
            continue
        status = sub.get("status") if sub.get("status") in _SUPPORTED_STATUSES else "canceled"
        existing = fetch_one("SELECT id FROM bot15_subscribers WHERE stripe_sub_id = %s", (sub["id"],))
        if existing:
            execute(
                "UPDATE bot15_subscribers SET status = %s, canceled_at = %s WHERE stripe_sub_id = %s",
                (status, _ts(sub.get("canceled_at")), sub["id"]),
            )
            if status == "canceled":
                canceled += 1
        else:
            execute(
                """
                INSERT INTO bot15_subscribers (streamer_id, stripe_customer_id, stripe_sub_id,
                                               plan_price_cents, status)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (stripe_sub_id) DO NOTHING
                """,
                (sid, sub.get("customer"), sub["id"], 2900, status),
            )
            synced += 1
            execute(
                "UPDATE bot15_streamers SET status = 'subscribed' WHERE id = %s",
                (sid,),
            )

    _snapshot_mrr()
    return {"synced": synced, "canceled": canceled}


def _snapshot_mrr() -> None:
    rows = fetch_all(
        "SELECT COUNT(*) AS n, SUM(plan_price_cents) AS mrr "
        "FROM bot15_subscribers WHERE status IN ('active','trialing')"
    )
    row = rows[0] if rows else {"n": 0, "mrr": 0}
    execute(
        """
        INSERT INTO bot15_metrics (day, active_subs, mrr_cents)
        VALUES (CURRENT_DATE, %s, %s)
        ON CONFLICT (day) DO UPDATE SET active_subs = EXCLUDED.active_subs, mrr_cents = EXCLUDED.mrr_cents
        """,
        (int(row.get("n") or 0), int(row.get("mrr") or 0)),
    )


def _ts(epoch: Any) -> Any:
    if not epoch:
        return None
    from datetime import datetime, timezone
    return datetime.fromtimestamp(int(epoch), tz=timezone.utc)
