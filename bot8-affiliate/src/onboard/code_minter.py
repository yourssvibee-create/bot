"""Mint collision-free tracking codes.

Codes are used in Ominvo signup URLs as ?ref=CODE. Format: handle-prefix +
4-char suffix for human readability. All lowercase, 6-12 chars total.
"""
from __future__ import annotations

import re
import secrets
import string

from shared.db import fetch_one
from shared.logging import get_logger

log = get_logger("bot8.onboard.code_minter")

_SUFFIX_ALPHABET = string.ascii_lowercase + string.digits
_BAD = re.compile(r"[^a-z0-9]+")


def mint_code(handle: str, *, max_tries: int = 10) -> str:
    """Return a globally-unique tracking code. Raises if we cannot find one
    after max_tries, which means your handle space is saturated — exceedingly
    unlikely."""
    prefix = _slug(handle)[:6] or "aff"
    for _ in range(max_tries):
        suffix = "".join(secrets.choice(_SUFFIX_ALPHABET) for _ in range(4))
        candidate = f"{prefix}-{suffix}"
        if not _exists(candidate):
            return candidate
    # fallback — 10 char full-random
    for _ in range(max_tries):
        candidate = "".join(secrets.choice(_SUFFIX_ALPHABET) for _ in range(10))
        if not _exists(candidate):
            return candidate
    raise RuntimeError("could not mint a unique tracking code after 20 tries")


def _slug(handle: str) -> str:
    return _BAD.sub("", handle.lower())[:12]


def _exists(code: str) -> bool:
    row = fetch_one("SELECT 1 FROM bot8_affiliates WHERE tracking_code = %s", (code,))
    return row is not None
