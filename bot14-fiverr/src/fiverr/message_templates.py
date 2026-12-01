"""Pre-order inquiry auto-reply templates (per Q5 research, Dec 2026).

Classify inbound message → pick template → fill slots → human approves in
Telegram before send (message_handler.py wires the approval card).

Intents the Groq classifier emits:
  - pre_order_inquiry    (safe auto-reply)
  - price_haggle         (reframe to scope, never discount)
  - upsell_candidate     (push basic→standard)
  - scope_question       (ask ONE qualifying question)
  - custom_offer_ready   (trigger custom offer flow, not chat reply)
  - delivery_question    (human-in-loop)
  - revision_request     (human-in-loop)
  - spam                 (ignore)

All templates are 4-part: ack → specific response → one question → close.
Average order value for custom offers is 380% higher than Gig orders, so
upgrade to a custom offer as soon as scope is clear.
"""
from __future__ import annotations

PRE_ORDER_INQUIRY = (
    "Hi {name},\n\n"
    "Thanks for reaching out about {topic}. {specific_response}\n\n"
    "Quick one to point you to the right package: {qualifying_question}\n\n"
    "Looking forward to helping — {seller_name}"
)

PRICE_HAGGLE = (
    "Hi {name}, happy to help.\n\n"
    "My pricing is scope-based rather than fixed-discount — the three gig "
    "tiers cover standard scope, and I send a custom offer when the project "
    "is bigger or smaller than any tier.\n\n"
    "To quote accurately: (1) what's the end deliverable? (2) is this a "
    "one-off or part of a series? Once I know that, I can point you to the "
    "right tier or build a custom quote."
)

UPSELL_BASIC_TO_STANDARD = (
    "Based on what you shared, Standard is the better fit because "
    "{specific_reason_tied_to_project}.\n\n"
    "Basic works great for a single one-off, but for {their_use_case} you'll "
    "likely need {thing_in_standard}. Happy to send a custom offer at the "
    "Standard tier if that sounds right."
)

SCOPE_QUESTION_BY_CATEGORY = {
    "design": "Do you have a brand color palette I should match, or should I propose one?",
    "writing": "Is this for a specific audience (e.g. B2B SaaS buyers) or general?",
    "voice_over": "What's the use case — ad, explainer, audiobook?",
    "video": "Is this for a specific platform (TikTok 9:16, YouTube 16:9, Reels), or multiple?",
    "seo": "Is this a technical SEO audit, keyword research, or content work?",
    "programming": "Is this a greenfield build or adding to an existing codebase?",
}

# Buckets: when to send a Custom Offer vs. reply in chat.
SEND_CUSTOM_OFFER_WHEN = (
    "scope_clear",
    "price_differs_from_tier",
    "buyer_asked_price_explicitly",
    "rush_timeline",
)
REPLY_IN_CHAT_WHEN = (
    "still_scoping",
    "price_shopping",
    "technical_question_pending",
)
