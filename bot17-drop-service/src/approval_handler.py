"""Telegram approval callback handler for Bot 17.

Dispatched from workers/approval_poll.py. Callback_data shapes:
  bot17_order:<order_id>         → kick off onboarding email
  bot17_payout_batch:<ids>       → wire batch (calls batch_approval.execute_batch)
  bot17_qa:<assignment_id>       → operator pass/fail from Telegram inline keyboard
  bot17_dispute:<order_id>       → mark dispute as acknowledged
"""
from __future__ import annotations

from typing import Any

from shared.db import execute

from . import config
from .outreach import email_sender
from .payout import batch_approval


def _onboarding_email(order_id: int, client_email: str) -> dict[str, Any]:
    agency = config.agency_name() or "Studio"
    subdomain = config.subdomain()
    text = (
        f"Hey — thanks for your order (#{order_id}).\n\n"
        f"Next step: fill the onboarding form so we can start producing. "
        "Brand context, raw assets, any style refs. ~4 minutes.\n\n"
        f"https://{subdomain}/onboarding?order={order_id}\n\n"
        f"— {agency}"
    )
    html = "<p>" + text.replace("\n\n", "</p><p>").replace("\n", "<br>") + "</p>"
    return email_sender.send(
        to=client_email,
        subject=f"Welcome — order #{order_id}, quick onboarding",
        body_html=html,
        body_text=text,
        reply_to=f"hello@{subdomain}",
        from_name=agency,
    )


def handle(callback_data: str) -> dict[str, Any]:
    if callback_data.startswith("bot17_order:"):
        order_id = int(callback_data.split(":", 1)[1])
        row = __import__("shared.db", fromlist=["fetch_one"]).fetch_one(
            "SELECT client_email FROM bot17_orders WHERE id=%s", (order_id,)
        )
        if not row:
            return {"error": "order_not_found"}
        result = _onboarding_email(order_id, row["client_email"])
        execute("UPDATE bot17_orders SET approved_at=NOW() WHERE id=%s", (order_id,))
        return {"ok": True, "email_result": result}
    if callback_data.startswith("bot17_payout_batch:"):
        raw = callback_data.split(":", 1)[1]
        ids = [int(x) for x in raw.split(",") if x]
        return {"batch": batch_approval.execute_batch(ids)}
    if callback_data.startswith("bot17_qa:"):
        # Telegram inline buttons for pass/fail are delivered with ?decision=pass|fail suffix.
        pieces = callback_data.split(":", 1)[1].split("?")
        assignment_id = int(pieces[0])
        decision = "pass"
        if len(pieces) > 1 and pieces[1].startswith("decision="):
            decision = pieces[1].split("=", 1)[1]
        from .qa import human_review_router

        row = __import__("shared.db", fromlist=["fetch_one"]).fetch_one(
            "SELECT id FROM bot17_review_queue WHERE item_id=%s AND resolved_at IS NULL",
            (assignment_id,),
        )
        if row:
            human_review_router.resolve(row["id"], decision)
        return {"ok": True, "decision": decision}
    if callback_data.startswith("bot17_dispute:"):
        order_id = int(callback_data.split(":", 1)[1])
        execute(
            "UPDATE bot17_disputes SET resolution='pending' WHERE order_id=%s AND resolution IS NULL",
            (order_id,),
        )
        return {"ok": True, "order_id": order_id}
    return {"skipped": True, "reason": f"unknown_callback:{callback_data}"}
