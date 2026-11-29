"""De-dupe near-identical content across platforms before posting.

Uses a cheap SimHash over shingled tokens (no NumPy, no extra deps). If
the Hamming distance to any post in the last 30 days is ≤ `MAX_HAMMING`,
the caller is expected to run the content through a Groq rewrite step
(up to 3 attempts) and re-check.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

from ..db import fetch_all

TOKEN_RE = re.compile(r"[A-Za-z0-9']+")
SHINGLE_SIZE = 3
BITS = 64
MAX_HAMMING = 12  # 64-bit hash; distance ≤12 ~= cosine ≥0.8ish on short text.


def _tokens(text: str) -> list[str]:
    return [t.lower() for t in TOKEN_RE.findall(text or "")]


def _shingles(tokens: list[str]) -> list[str]:
    if len(tokens) < SHINGLE_SIZE:
        return [" ".join(tokens)] if tokens else []
    return [" ".join(tokens[i : i + SHINGLE_SIZE]) for i in range(len(tokens) - SHINGLE_SIZE + 1)]


def simhash(text: str) -> int:
    v = [0] * BITS
    for sh in _shingles(_tokens(text)):
        h = _stable_hash(sh)
        for i in range(BITS):
            v[i] += 1 if (h >> i) & 1 else -1
    out = 0
    for i, s in enumerate(v):
        if s > 0:
            out |= 1 << i
    return out


def _stable_hash(s: str) -> int:
    # FNV-1a 64-bit — no Python random salt, so hashes are stable across runs.
    h = 0xCBF29CE484222325
    for ch in s.encode("utf-8"):
        h ^= ch
        h = (h * 0x100000001B3) & ((1 << 64) - 1)
    return h


def hamming(a: int, b: int) -> int:
    return bin(a ^ b).count("1")


def is_duplicate(text: str, *, within_days: int = 30) -> bool:
    cutoff = datetime.now(timezone.utc) - timedelta(days=within_days)
    rows = fetch_all(
        """
        SELECT content FROM bot14_posts
        WHERE status='posted' AND posted_at >= %s AND content IS NOT NULL
        """,
        (cutoff,),
    )
    target = simhash(text)
    return any(hamming(target, simhash(r["content"])) <= MAX_HAMMING for r in rows)
