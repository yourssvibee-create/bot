"""Delivery message templates (per Q6 research, Dec 2026).

Target: 5-star review. Fiverr prohibits explicit review-begging ("rate me
5"), so templates use the allowed phrasing only.

Flow:
  1. Mid-order progress ping at ~50% elapsed time (even on 24h orders).
  2. Delivery message using DELIVERY_BASE + per-category block.
  3. Post-delivery wrap-up (REVIEW_PROMPT_POLITE) only after buyer accepts.
  4. 72h follow-up (FOLLOWUP_72H) only if buyer hasn't responded.
"""
from __future__ import annotations

PROGRESS_PING = (
    "Hi {name}, quick status: on track for delivery {eta}. "
    "{specific_progress_note} Will ping again when it's ready."
)

DELIVERY_BASE = (
    "Hi {name},\n\n"
    "Your {deliverable_type} is ready — attached below.\n\n"
    "Quick summary of what's included:\n"
    "{deliverable_bullets}\n\n"
    "A few notes:\n"
    "{technical_notes}\n\n"
    "Revisions: you have {revisions_included} included in this package. "
    "If anything needs adjustment within scope, just reply here with "
    "specifics and I'll turn it around in {revision_turnaround}.\n\n"
    "Thanks for the trust — looking forward to hearing what you think.\n\n"
    "{seller_name}"
)

CATEGORY_DELIVERY_NOTES = {
    "writing": (
        "• Attached: .docx (editable) + .md (raw) + .txt (plain).\n"
        "• Word count: {word_count}. {seo_note}\n"
        "• Track-changes enabled in .docx — accept all to finalize."
    ),
    "design": (
        "• Attached: {source_format} (source) + PNG (preview) + usage guide.\n"
        "• Colors: {color_codes}\n"
        "• Fonts: {fonts_used}"
    ),
    "voice_over": (
        "• Attached: WAV (master, broadcast-quality) + MP3 (web/distribution).\n"
        "• Duration: {duration_sec}s. Sample rate: 48kHz/24-bit.\n"
        "• Use MP3 for web, WAV for broadcast or further editing."
    ),
    "video": (
        "• Attached: MP4 (H.264, {resolution}) + source project file.\n"
        "• Duration: {duration_sec}s. Audio: {audio_note}.\n"
        "• Formatted for {target_platform}; let me know if you need an alternate aspect ratio."
    ),
    "seo": (
        "• Attached: full report (PDF) + raw keyword data (CSV) + action items (DOC).\n"
        "• Executive summary on page 1; detailed findings start on page 3.\n"
        "• Each recommendation is prioritized (Quick Win / Medium / Long-term)."
    ),
}

REVIEW_PROMPT_POLITE = (
    "Thanks again for the order, {name} — happy to be around for anything "
    "you need next. If you have 30 seconds, a review helps me a lot."
)

FOLLOWUP_72H = (
    "Hi {name}, just checking the {deliverable} worked for your "
    "{use_case}. No action needed — just wanted to make sure nothing got "
    "stuck in your inbox. Happy to adjust anything within scope if needed."
)

# Fiverr-enforced phrasing rules.
ALLOWED_REVIEW_LANGUAGE = ("review helps", "feedback", "let me know what you think")
BANNED_REVIEW_LANGUAGE = ("5 stars", "rate me 5", "five stars", "if not 5")
