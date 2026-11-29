"""Stable device fingerprint per account. Generated once at account
creation, stored in bot14_accounts.device_fingerprint, never regenerated.

Having a consistent (user-agent, screen, timezone, locale) tuple across
sessions is what keeps platform fraud models from flagging the account.
"""
from __future__ import annotations

import hashlib
import json
import random
from typing import Any

from ..db import execute, fetch_one

# Realistic desktop UA list (no edge cases, no bots). Expand over time.
_USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.6 Safari/605.1.15",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36 Edg/128.0.0.0",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36",
]

# Pinned profile for the one-and-only Fiverr seller session. Fiverr fraud
# models flag session rotation across devices, so we never randomize this
# one — it stays identical across every run until the account is retired.
FIVERR_PRIMARY_PROFILE: dict[str, Any] = {
    "user_agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36"
    ),
    "viewport": {"width": 1440, "height": 900},
    "locale": "en-US",
    "timezone": "America/New_York",
    "screen": {"width": 1440, "height": 900, "device_scale_factor": 2},
    "os": "macOS",
}


_SCREEN_SIZES = [(1920, 1080), (1366, 768), (1536, 864), (2560, 1440), (1440, 900)]
_LOCALES = ["en-US", "en-GB", "en-CA", "en-AU"]
_TIMEZONES = ["America/New_York", "America/Los_Angeles", "America/Chicago", "Europe/London", "Australia/Sydney"]


def generate(username: str) -> dict[str, Any]:
    """Seeded by the username so re-running against the same account
    yields the same profile even if the DB row is missing. The row,
    once written, is authoritative."""
    seed = int(hashlib.sha256(username.encode("utf-8")).hexdigest(), 16) & 0xFFFFFFFF
    rng = random.Random(seed)
    w, h = rng.choice(_SCREEN_SIZES)
    return {
        "user_agent": rng.choice(_USER_AGENTS),
        "viewport": {"width": w, "height": h},
        "locale": rng.choice(_LOCALES),
        "timezone": rng.choice(_TIMEZONES),
        "os": "Windows" if "Windows" in rng.choice(_USER_AGENTS) else "macOS",
    }


def get_or_create(account_id: str, username: str) -> dict[str, Any]:
    row = fetch_one(
        "SELECT device_fingerprint FROM bot14_accounts WHERE id = %s",
        (account_id,),
    )
    if row and row["device_fingerprint"]:
        return row["device_fingerprint"]
    fp = generate(username)
    execute(
        "UPDATE bot14_accounts SET device_fingerprint = %s WHERE id = %s",
        (json.dumps(fp), account_id),
    )
    return fp
