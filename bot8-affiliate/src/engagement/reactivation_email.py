"""Dormant affiliate re-activation email — sent once per 90-day
dormancy window, never more than once per affiliate per window. Exact
copy from the Bot 8 voice pack.

Voice stays partner-to-partner: offer the latest kit, mention what
converted better, and make the exit ramp explicit ("reply 'pause' and
I'll stop these"). Never nag, never fake-urgency, never guilt-trip.

The existing `dormant_nudge.py` handles the WHEN (query affiliates with
no activity in N days, flip status to 'dormant'); this handles the WHAT
(the email body). dormant_nudge should import `render` here instead of
hand-rolling a template inline.
"""
from __future__ import annotations

from dataclasses import dataclass


_SUBJECT = "Been a minute — new assets dropped"


@dataclass(frozen=True)
class ReactivationEmail:
    subject: str
    body: str


def render(
    *,
    name: str,
    dashboard_url: str,
    new_carousels_count: int = 2,
    new_demo_script_label: str = "30s demo script that's been converting ~2x the old one",
) -> ReactivationEmail:
    safe_name = (name or "there").strip()
    carousel_blurb = (
        f"{new_carousels_count} new carousels" if new_carousels_count != 1
        else "1 new carousel"
    )
    body = f"""\
Hey {safe_name} —

Noticed it's been a minute. No pressure — just checking if you want the latest marketing kit ({carousel_blurb} + a {new_demo_script_label}).

Link: {dashboard_url}

If you want to pause or leave the program, no problem — reply "pause" and I'll stop these.

— Ominvo team
"""
    return ReactivationEmail(subject=_SUBJECT, body=body)
