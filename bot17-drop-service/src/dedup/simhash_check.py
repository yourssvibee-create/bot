"""SimHash dedupe for outbound bodies.

Hamming distance < 8 over 60 days blocks the send. Prevents spam-filter
triggers from near-duplicate templates.
"""
from __future__ import annotations

from typing import Optional

from shared.db import execute, fetch_all


HAMMING_BLOCK = 8
WINDOW_DAYS = 60


def _hash(text: str) -> int:
    # Lazy import so importing this module doesn't require simhash at smoke time.
    from simhash import Simhash

    return Simhash(text).value


def _hamming(a: int, b: int) -> int:
    return bin(a ^ b).count("1")


def register(scope: str, text: str) -> Optional[int]:
    """Return the SimHash to store, or None if a near-duplicate was sent recently.

    `scope` is a logical bucket, e.g. 'bot17_outreach'. Recent hashes are
    pulled from bot17_outreach.simhash within the window.
    """
    h = _hash(text)
    recent = fetch_all(
        """
        SELECT simhash FROM bot17_outreach
         WHERE simhash IS NOT NULL
           AND sent_at > NOW() - make_interval(days => %s)
        """,
        (WINDOW_DAYS,),
    )
    for row in recent:
        if _hamming(h, int(row["simhash"])) < HAMMING_BLOCK:
            return None
    return h


def too_similar(scope: str, text: str) -> bool:
    return register(scope, text) is None
