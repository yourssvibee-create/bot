"""Bot 17 Telegram notifications — order cards, payout batches, digests."""
from __future__ import annotations

from typing import Iterable

from shared.telegram import send_approval, send_message


def order_card(order_id: int, service: str, tier: str, amount_usd: int, email: str) -> dict:
    text = (
        f"💸 <b>New order #{order_id}</b>\n"
        f"Service: {service} / {tier}\n"
        f"Amount: ${amount_usd}\n"
        f"Client: <code>{email}</code>\n\n"
        "Tap approve to kick off onboarding."
    )
    return send_approval(text, callback_data=f"bot17_order:{order_id}")


def payout_batch_card(payout_ids: Iterable[int], total_usd: int) -> dict:
    ids = list(payout_ids)
    text = (
        f"💰 <b>Freelancer payout batch</b>\n"
        f"Count: {len(ids)}\n"
        f"Total: ${total_usd}\n"
        f"IDs: {', '.join(str(i) for i in ids[:10])}{'…' if len(ids) > 10 else ''}\n\n"
        "Tap approve to wire all."
    )
    return send_approval(text, callback_data=f"bot17_payout_batch:{','.join(str(i) for i in ids)}")


def qa_review_card(assignment_id: int, groq_confidence: int, drive_link: str) -> dict:
    text = (
        f"🧐 <b>QA review needed</b>\n"
        f"Assignment: #{assignment_id}\n"
        f"Groq confidence: {groq_confidence}/100\n"
        f"Deliverable: {drive_link}"
    )
    return send_approval(text, callback_data=f"bot17_qa:{assignment_id}")


def dispute_card(order_id: int, dispute_type: str, detail: str) -> dict:
    text = (
        f"⚠️ <b>Dispute opened</b>\n"
        f"Order: #{order_id}\n"
        f"Type: {dispute_type}\n"
        f"Detail: {detail}"
    )
    return send_approval(text, callback_data=f"bot17_dispute:{order_id}")


def digest(lines: Iterable[str]) -> dict:
    body = "\n".join(lines)
    return send_message(f"📊 <b>Bot 17 weekly digest</b>\n\n{body}")
