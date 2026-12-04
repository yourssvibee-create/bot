"""Per-platform 3-touch DM templates for Bot 8.

Voice rule (Bot 8 voice pack): "scrappy startup founder offering a real
partnership to a peer." Not corporate. Not VC-funded brand asking for
shoutouts. Not a bot.

Three universal rules every DM must pass:
  1. Reference actual content in the first line (handled by personalizer).
  2. Lead with value to THEM, not us.
  3. Low-friction CTA with exit ramp.

Templates have a `{content_ref}` slot the personalizer fills with ONE
concrete reference to a post from the last 30 days. If the personalizer
returns SKIP (no referenceable content), the dispatcher drops the
outreach — no generic fallbacks ever.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Platform = Literal["x", "linkedin", "instagram", "tiktok", "youtube"]
Touch = Literal[1, 2, 3]

# Signup URL is baked at render time, not here, so the personalizer can
# attach ?ref=... + the prospect's affiliate code once minted.
SIGNUP_URL_PLACEHOLDER = "{signup_url}"
NAME = "{name}"
CONTENT_REF = "{content_ref}"
NICHE_ANGLE = "{niche_angle}"   # touch 2 only — Groq-generated


# ─── X / Twitter ─────────────────────────────────────────────────────────

_X_TOUCH_1 = f"""\
Hey {NAME} — saw your {CONTENT_REF}. The point about it is the best take I've read.

Quick ask: we built Ominvo (AI review management for SMBs — Birdeye alternative at $30/mo). We pay 20% recurring on every sub, no caps. Your audience is the exact fit.

Want the link?"""

_X_TOUCH_2 = f"""\
Quick follow-up — thinking about why this would hit for your audience specifically:

{NICHE_ANGLE}

If this isn't your thing I'll stop here. Otherwise, happy to send the kit."""

_X_TOUCH_3 = f"""\
Last one — if this doesn't fit, no stress. Link's here if you ever want it: {SIGNUP_URL_PLACEHOLDER}

Appreciate the content either way."""


# ─── LinkedIn (longer, more professional, same voice) ────────────────────

_LI_TOUCH_1 = f"""\
Hi {NAME} —

Been following your work. {CONTENT_REF} was a sharper take than most of what's out there.

I run partnerships for Ominvo — we're building AI review management for small businesses (think Birdeye at 1/10 the price). Noticed your audience is exactly the people who need this.

We pay 20% recurring on every Chad ($30/mo) or GigaChad ($99/mo) sub, no caps, no clawback after 60 days. Monthly Stripe payout.

Worth a 2-min look? Happy to send the kit — pre-made carousels, tweet threads, demo video — so you don't have to write anything from scratch."""

_LI_TOUCH_2 = f"""\
Following up on the Ominvo partnership note.

{NICHE_ANGLE}

If the timing's off, no worries. If you want the kit, just say the word and I'll send it over."""

_LI_TOUCH_3 = f"""\
Last note — if partnerships like this aren't your thing right now, totally fair.

Signup link lives here if you ever want it: {SIGNUP_URL_PLACEHOLDER}

Keep shipping."""


# ─── Instagram (short, casual, no walls of text) ─────────────────────────

_IG_TOUCH_1 = f"""\
Hey {NAME} — your {CONTENT_REF} was great, the whole point stuck with me.

Quick thing: we built a review-management tool for small businesses (ominvo.com). We pay 20% recurring on every sub you send. Your audience is the exact fit.

Want the link? No pressure."""

_IG_TOUCH_2 = f"""\
Short follow-up — {NICHE_ANGLE}

If not your thing, I'll stop here."""

_IG_TOUCH_3 = f"""\
Last ping. Link's here if you want it: {SIGNUP_URL_PLACEHOLDER}

All good either way."""


# ─── TikTok (shortest, most casual, strict spam detection) ───────────────

_TT_TOUCH_1 = f"""\
Yo — saw your {CONTENT_REF}. Nailed it.

We've got an affiliate program for SMB review software (Ominvo). 20% recurring, no caps. Interested?"""

_TT_TOUCH_2 = f"""\
Quick follow — {NICHE_ANGLE}

Link if you want it."""

_TT_TOUCH_3 = f"""\
Last one. {SIGNUP_URL_PLACEHOLDER} — grab it or not, no stress."""


# ─── YouTube (comment first; email follow-up if they engage) ─────────────

_YT_COMMENT = f"""\
This is the clearest explainer I've seen on the topic. Side question — do you partner with SMB tools? We run an affiliate program for review management (Ominvo). Happy to share details if you're open."""

_YT_EMAIL_FOLLOWUP = f"""\
Hi {NAME} — thanks for the reply on YouTube. Here's the short version:

Ominvo is AI review management for small businesses. We pay 20% recurring per customer you send, monthly Stripe payouts, no caps.

Based on {CONTENT_REF}, I think the kit (pre-made carousels + demo video + tweet threads) would plug into what you're already doing.

Want me to send it over?

— Ominvo team"""


_TEMPLATES: dict[Platform, dict[int, str]] = {
    "x":         {1: _X_TOUCH_1,  2: _X_TOUCH_2,  3: _X_TOUCH_3},
    "linkedin":  {1: _LI_TOUCH_1, 2: _LI_TOUCH_2, 3: _LI_TOUCH_3},
    "instagram": {1: _IG_TOUCH_1, 2: _IG_TOUCH_2, 3: _IG_TOUCH_3},
    "tiktok":    {1: _TT_TOUCH_1, 2: _TT_TOUCH_2, 3: _TT_TOUCH_3},
    # YouTube: touch 1 is a comment, touch 2+ is email. Caller branches.
    "youtube":   {1: _YT_COMMENT, 2: _YT_EMAIL_FOLLOWUP, 3: _YT_EMAIL_FOLLOWUP},
}


@dataclass(frozen=True)
class Draft:
    platform: Platform
    touch: Touch
    body: str
    # True when the caller must use the platform's public-comment surface
    # (YouTube touch 1) rather than a DM channel.
    via_public_comment: bool = False


def render(
    *,
    platform: Platform,
    touch: Touch,
    name: str,
    content_ref: str,
    signup_url: str,
    niche_angle: str = "",
) -> Draft:
    """Interpolate the slots. Caller ensures content_ref is non-empty
    (the personalizer enforces this before we get here)."""
    tpl = _TEMPLATES[platform][touch]
    body = (
        tpl
        .replace(NAME, name or "there")
        .replace(CONTENT_REF, content_ref)
        .replace(SIGNUP_URL_PLACEHOLDER, signup_url)
        .replace(NICHE_ANGLE, niche_angle)
    )
    via_public_comment = platform == "youtube" and touch == 1
    return Draft(platform=platform, touch=touch, body=body, via_public_comment=via_public_comment)
