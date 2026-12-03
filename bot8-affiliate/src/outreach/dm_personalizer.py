"""Per-prospect DM drafting.

Reads last-3-posts summary (if the scraper captured it) and writes a short
DM referencing their content + the Ominvo affiliate offer. 3 touches:
  1 — warm intro + 1-liner of what Ominvo is + "would you check it out?"
  2 — reply to self with the 20% recurring pitch + example math
  3 — graceful close ("no pressure, keeping the code reserved till Fri")
"""
from __future__ import annotations

from typing import Any

from shared.logging import get_logger

from src.llm import LLMError, draft

log = get_logger("bot8.outreach.personalizer")


_SYSTEM = """You write short, warm, human cold DMs for Ominvo — a reputation management
SaaS that helps small local businesses automate Google review requests and
monitor reviews across platforms.

Hard rules:
- 3-6 sentences, under 500 chars.
- NEVER fake friendship or say "I'm a huge fan".
- Open with ONE specific reference to their recent content (if provided).
- Mention 20% recurring commission once, as a factual aside, not a sales line.
- End with a soft open question (no "book a call", no "schedule time").
- No emojis. No hashtags. No links unless the user says so.
"""

_TOUCH_FRAMES = {
    1: ("First touch", "Introduce Ominvo + reason you reached out + soft question."),
    2: ("Follow-up", "Reply to your own prior message. Add the commission math example and one concrete benefit for their audience."),
    3: ("Final touch", "Graceful close. 2-3 sentences max. Keep the door open without pressure."),
}


def compose(prospect: dict[str, Any], *, touch: int) -> str:
    frame, instruction = _TOUCH_FRAMES.get(touch, ("First touch", _TOUCH_FRAMES[1][1]))
    prompt = (
        _SYSTEM
        + "\n\n"
        + f"[FRAME] {frame} — {instruction}\n\n"
        + f"[PROSPECT]\n"
        + f"platform: {prospect.get('platform')}\n"
        + f"handle: @{prospect.get('handle')}\n"
        + f"niche: {prospect.get('niche')}\n"
        + f"followers: {prospect.get('follower_count')}\n"
        + f"bio: {(prospect.get('bio') or '')[:400]}\n"
        + f"recent posts: {(prospect.get('recent_posts_summary') or '')[:600]}\n\n"
        + "Write the DM now."
    )
    try:
        d = draft(prompt, prefer="groq")
    except LLMError:
        return _fallback(prospect, touch)
    text = d.text.strip()
    if len(text) > 900:
        text = text[:900].rsplit(" ", 1)[0] + "…"
    return text


def _fallback(prospect: dict[str, Any], touch: int) -> str:
    """Deterministic plain-English fallback so the pipeline still drafts
    something if every LLM is down. Human will see this in the Telegram
    card and can reject before anything goes out."""
    handle = prospect.get("handle", "")
    if touch == 1:
        return (
            f"Hey @{handle} — saw your work in the {prospect.get('niche', 'SMB')} space. "
            "We just launched an affiliate program for Ominvo (automates Google review "
            "requests for small local businesses). 20% recurring commission for life of the "
            "customer. No pressure — would it be useful to your audience?"
        )
    if touch == 2:
        return (
            "Quick follow-up on the Ominvo affiliate note. Math example: 10 signups at $49/mo "
            "= $98/mo recurring to you, every month, as long as they stay. Takes ~2 min to set "
            "up the Stripe Connect. Want me to send over the code?"
        )
    return (
        "Last ping — I'll stop the follow-ups here. If it ever becomes relevant I'll hold the "
        "code open for you till end of month. Appreciate your time either way."
    )
