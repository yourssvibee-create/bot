"""Welcome kit email generator — pure render, no I/O.

Exact copy from the Bot 8 voice pack. Pairs with the existing
`welcome_kit.py` which handles sending + asset generation; this module
owns the TEXT so the voice is a code review target, not scattered
across prompts and format strings.

Separates the "what we say" (here) from the "when we send + what assets
we attach" (welcome_kit.py). Two reasons:
  1. Copy can be reviewed on its own, under version control, without
     reading through Groq prompts.
  2. The voice-pack reviewer (anti_pillar in affiliate mode) can run
     over the rendered body as a unit test without mocking sends.

Voice shifts here from recruiter -> partner-enablement. "Real humans,
not auto-responders." No urgency, no exclusivity, no persona.
"""
from __future__ import annotations

from dataclasses import dataclass


SIGNUP_BASE = "https://ominvo.com?ref="
_SUBJECT = "Welcome to Ominvo — your code's live"


@dataclass(frozen=True)
class WelcomeEmail:
    subject: str
    body: str
    signup_url: str


def render(
    *,
    name: str,
    code: str,
    stripe_connect_link: str,
    kit_tweet_threads_url: str,
    kit_ig_carousel_url: str,
    kit_demo_video_url: str,
    kit_linkedin_deck_url: str,
) -> WelcomeEmail:
    """Build the welcome email per voice-pack template.

    All five asset URLs are required — if a caller doesn't have one yet,
    pass the dashboard URL as a stub; we never render a bare 'TBD' link.
    """
    safe_name = (name or "there").strip()
    signup = f"{SIGNUP_BASE}{code}"

    body = f"""\
Welcome, {safe_name} — glad to have you.

Your unique code is live: OMINVO-{code}
Signup link: {signup}

Here's the kit (pre-made so you don't have to write anything):
- 5 tweet threads (edit freely, link already baked in): {kit_tweet_threads_url}
- 3 Instagram carousel templates (Canva link): {kit_ig_carousel_url}
- 1 demo video (30s, your voice optional): {kit_demo_video_url}
- 1 case-study screenshot deck for LinkedIn: {kit_linkedin_deck_url}

Payouts land on the 1st of each month via Stripe (your Stripe Connect is already set up — link below).
{stripe_connect_link}

Any questions, just reply. Real humans, not auto-responders.

— Ominvo team
"""
    return WelcomeEmail(subject=_SUBJECT, body=body, signup_url=signup)
