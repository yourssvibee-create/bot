"""Payout runner — called via Telegram approval of a batch.

Runs every row in a batch where status='approved' and no stripe_transfer_id.
Issues the Stripe Connect transfer, stamps the row, and sends an affiliate
confirmation email.

Hard gates:
  - _cfg.payout_live() must be true (Telegram-approve re-checks this).
  - Each row must have a matching stripe_connect_account_id.
  - Idempotency key = payout row id → Stripe will refuse a duplicate.
"""
from __future__ import annotations

from typing import Any

from shared.db import execute, fetch_all
from shared.logging import get_logger

from src import config as _cfg
from src.onboard import stripe_connect as _connect

log = get_logger("bot8.pay.payout_runner")


def run_batch(batch_id: str) -> dict[str, Any]:
    if not _cfg.payout_live():
        raise PermissionError("BOT8_PAYOUT_LIVE=false — set env true then re-run")
    rows = fetch_all(
        """
        SELECT po.id, po.affiliate_id, po.total_commission, po.period_start, po.period_end,
               a.email, a.stripe_connect_account_id
        FROM bot8_payouts po
        JOIN bot8_affiliates a ON a.id = po.affiliate_id
        WHERE po.batch_id = %s AND po.status = 'approved' AND po.stripe_transfer_id IS NULL
        """,
        (batch_id,),
    )
    paid = 0
    failed = 0
    total_cents = 0
    for r in rows:
        amount_cents = int(round(float(r["total_commission"]) * 100))
        try:
            tx = _connect.transfer(
                affiliate_id=str(r["affiliate_id"]),
                amount_usd_cents=amount_cents,
                idempotency_key=f"bot8-payout-{r['id']}",
                description=f"Ominvo affiliate payout {r['period_start']:%Y-%m}",
            )
        except Exception as e:  # noqa: BLE001
            log.exception("payout failed %s", r["id"])
            execute(
                "UPDATE bot8_payouts SET status = 'failed', failure_reason = %s WHERE id = %s",
                (str(e)[:500], r["id"]),
            )
            failed += 1
            continue
        execute(
            "UPDATE bot8_payouts SET status = 'paid', stripe_transfer_id = %s, paid_at = NOW() WHERE id = %s",
            (tx["id"], r["id"]),
        )
        total_cents += amount_cents
        paid += 1
        _email_receipt(r, tx)
    return {"paid": paid, "failed": failed, "total": total_cents / 100.0}


def _email_receipt(row: dict[str, Any], tx: dict[str, Any]) -> None:
    try:
        from shared.email import send  # type: ignore[import-not-found]
    except Exception:  # noqa: BLE001
        return
    body = (
        f"Hey — just paid out ${float(row['total_commission']):.2f} for "
        f"{row['period_start']:%B %Y}. Stripe transfer id: `{tx['id']}`. "
        "You should see it in your Stripe Connect account within a few minutes.\n\n"
        "— Ominvo Partners"
    )
    try:
        send(to=row["email"], subject=f"Ominvo affiliate payout · {row['period_start']:%B %Y}",
             markdown=body, from_name="Ominvo Partners")
    except Exception as e:  # noqa: BLE001
        log.warning("receipt email failed: %s", e)
