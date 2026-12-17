"""LinkedIn refresh — refresh_token grant if available, else Patchright fallback.

The headless login path is the port target of last session's work. If you have
LINKEDIN_REFRESH_TOKEN, grant-based refresh is used. Otherwise the fallback
drives a real browser session with LINKEDIN_EMAIL / LINKEDIN_PASSWORD, extracts
the JSESSIONID / li_at, and exchanges for an API token via the member's
authorized app (requires the LinkedIn app to be approved for the Marketing
Developer Platform or Sign-In With LinkedIn).
"""
from __future__ import annotations

import os

from ..base import SocialError
from ..providers.linkedin import LinkedIn


def refresh(bot_id: str) -> dict:
    try:
        return LinkedIn().refresh_token(bot_id)  # type: ignore[return-value]
    except SocialError as e:
        if e.code != "no_refresh_token":
            raise
    return _headless_login_fallback(bot_id)


def _headless_login_fallback(bot_id: str) -> dict:
    """Patchright-driven login — kept as a stub here so this module imports
    cleanly on machines without the browser stack. Implement in
    `shared/playwright_base.py` style when the session work is ported.
    """
    email = os.environ.get("LINKEDIN_EMAIL")
    password = os.environ.get("LINKEDIN_PASSWORD")
    if not (email and password):
        raise SocialError(
            "linkedin headless fallback: LINKEDIN_EMAIL/PASSWORD missing",
            code="missing_creds",
        )
    raise SocialError(
        "linkedin headless fallback not yet ported — "
        "see prior session's Patchright refresh script",
        code="not_implemented",
    )
