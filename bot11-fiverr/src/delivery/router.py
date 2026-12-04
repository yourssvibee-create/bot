"""Route a bot11_orders row to the right delivery module based on the
gig's category. Stored delivery payload goes back onto the order row.
"""
from __future__ import annotations

import json
from typing import Any, Callable
from uuid import UUID

from shared.db import execute, fetch_one
from shared.logging import get_logger

from . import cold_email, newsletter_draft, product_description, resume_writer, social_post_pack

log = get_logger("bot11.delivery.router")


# Category slug (lowercase, hyphenated) -> delivery callable + keyword builder.
CATEGORY_MAP: dict[str, str] = {
    "cold-email": "cold_email",
    "sales-email": "cold_email",
    "email-marketing": "cold_email",
    "newsletter": "newsletter_draft",
    "newsletter-writing": "newsletter_draft",
    "product-description": "product_description",
    "product-descriptions": "product_description",
    "resume-writing": "resume_writer",
    "resume": "resume_writer",
    "cv-writing": "resume_writer",
    "social-media-content": "social_post_pack",
    "social-posts": "social_post_pack",
}


def deliver(order_id: UUID | str) -> dict[str, Any]:
    order = fetch_one(
        """
        SELECT o.id, o.gig_id, o.delivery_payload, g.title
        FROM bot11_orders o
        JOIN bot11_gigs g ON g.id = o.gig_id
        WHERE o.id = %s
        """,
        (str(order_id),),
    )
    if not order:
        raise LookupError(f"order {order_id} not found")

    brief = (order.get("delivery_payload") or {}).get("brief", "")
    cat = (order.get("delivery_payload") or {}).get("category") or _guess_category(order["title"])
    kind = CATEGORY_MAP.get(cat)
    if not kind:
        raise ValueError(f"no delivery module for category={cat}; title={order['title']}")

    extras = (order.get("delivery_payload") or {}).get("extras") or {}
    text = _dispatch(kind, brief, extras)

    payload = dict(order.get("delivery_payload") or {})
    payload["draft_markdown"] = text
    payload["delivery_module"] = kind

    execute(
        """
        UPDATE bot11_orders
        SET status='awaiting_approval', delivery_payload=%s::jsonb
        WHERE id=%s
        """,
        (json.dumps(payload), str(order_id)),
    )
    log.info("delivery.drafted order=%s module=%s len=%d", order_id, kind, len(text))
    return {"module": kind, "length": len(text)}


def _dispatch(kind: str, brief: str, extras: dict[str, Any]) -> str:
    if kind == "cold_email":
        return cold_email.deliver(
            brief,
            target_role=extras.get("target_role", "decision-maker"),
            pain_point=extras.get("pain_point", "manual work"),
            offer=extras.get("offer", "our product"),
        )
    if kind == "newsletter_draft":
        return newsletter_draft.deliver(
            brief,
            topic=extras.get("topic", "industry update"),
            audience=extras.get("audience", "newsletter subscribers"),
            voice_sample=extras.get("voice_sample", ""),
        )
    if kind == "product_description":
        return product_description.deliver(
            brief,
            product_name=extras.get("product_name", "our product"),
            features=extras.get("features", []),
            tone=extras.get("tone", "professional"),
        )
    if kind == "resume_writer":
        return resume_writer.deliver(
            brief,
            current_resume_md=extras.get("current_resume_md", ""),
            target_role=extras.get("target_role", "Senior Role"),
        )
    if kind == "social_post_pack":
        return social_post_pack.deliver(
            brief,
            brand=extras.get("brand", "our brand"),
            audience=extras.get("audience", "our audience"),
            pillars=extras.get("pillars", []),
        )
    raise AssertionError(f"unreachable: {kind}")


def _guess_category(title: str) -> str:
    t = (title or "").lower()
    if "cold email" in t or "sales email" in t:
        return "cold-email"
    if "newsletter" in t:
        return "newsletter"
    if "product desc" in t or "listing" in t:
        return "product-description"
    if "resume" in t or "cv" in t:
        return "resume-writing"
    if "social" in t or "linkedin" in t or "twitter" in t:
        return "social-media-content"
    return ""
