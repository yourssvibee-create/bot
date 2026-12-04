"""Monthly payout batch — collect 'ready' payouts, send batch approval card."""
from __future__ import annotations

from typing import Any

from shared.db import execute, fetch_all, fetch_one

from .. import config, notify
from . import payoneer_api, wise_api


def collect_ready() -> list[dict[str, Any]]:
    return fetch_all(
        """
        SELECT p.id, p.freelancer_id, p.amount_cents,
               f.payout_method, f.payout_id, f.name
          FROM bot17_payouts p
          JOIN bot17_freelancer_bench f ON f.id = p.freelancer_id
         WHERE p.status = 'ready'
         ORDER BY p.hold_until ASC
        """
    )


def send_approval_card() -> dict[str, Any]:
    rows = collect_ready()
    if not rows:
        return {"skipped": True, "reason": "no_ready_payouts"}
    total_cents = sum(r["amount_cents"] for r in rows)
    ids = [r["id"] for r in rows]
    card = notify.payout_batch_card(ids, total_cents // 100)
    for pid in ids:
        execute("UPDATE bot17_payouts SET status='batched' WHERE id=%s", (pid,))
    return {"card": card, "ids": ids, "total_usd": total_cents // 100}


def execute_batch(payout_ids: list[int]) -> list[dict[str, Any]]:
    """Called from the Telegram approval handler after admin taps approve."""
    config.assert_payout_ok()
    results: list[dict[str, Any]] = []
    for pid in payout_ids:
        row = fetch_one(
            """
            SELECT p.id, p.amount_cents, f.payout_method, f.payout_id, f.name
              FROM bot17_payouts p
              JOIN bot17_freelancer_bench f ON f.id = p.freelancer_id
             WHERE p.id = %s AND p.status = 'batched'
            """,
            (pid,),
        )
        if not row:
            results.append({"id": pid, "skipped": True, "reason": "not_batched"})
            continue
        amount_usd = row["amount_cents"] / 100
        ref = f"bot17_payout_{pid}"
        try:
            if row["payout_method"] == "wise":
                resp = wise_api.transfer(recipient_id=row["payout_id"], amount_usd=amount_usd, reference=ref)
            else:
                resp = payoneer_api.transfer(payee_id=row["payout_id"], amount_usd=amount_usd, reference=ref)
            execute(
                "UPDATE bot17_payouts SET status='transferred', transferred_at=NOW(), transfer_ref=%s WHERE id=%s",
                (str(resp.get("id") or resp.get("payout_id") or ref), pid),
            )
            results.append({"id": pid, "ok": True, "resp": resp})
        except Exception as exc:  # noqa: BLE001
            execute("UPDATE bot17_payouts SET status='failed' WHERE id=%s", (pid,))
            results.append({"id": pid, "error": str(exc)})
    return results
