"""Reject outbound copy that drifts into pillar / template-y language.

Matches the Ominvo brand voice guard used by Bot 1/8/9:
  - no fragments of three the model loves ("fast. easy. simple.")
  - no AI-slop stock phrases ("in today's fast-paced world")
  - no vague superlatives ("best-in-class", "world-class", "cutting-edge")
"""
from __future__ import annotations

import re

_BANNED_SUBSTRINGS = (
    "world-class",
    "best-in-class",
    "cutting-edge",
    "in today's fast-paced world",
    "in this day and age",
    "at the end of the day",
    "a game-changer",
    "take your business to the next level",
    "unlock your potential",
    "revolutionary",
    "synergy",
)

_FRAGMENT_THREES = re.compile(r"\b\w+\.\s+\w+\.\s+\w+\.", re.IGNORECASE)


def issues(text: str) -> list[str]:
    hits: list[str] = []
    lower = text.lower()
    for phrase in _BANNED_SUBSTRINGS:
        if phrase in lower:
            hits.append(f"banned_phrase:{phrase}")
    if _FRAGMENT_THREES.search(text) and text.count(".") > 5:
        hits.append("fragment_triplet_cluster")
    return hits


def is_ok(text: str) -> bool:
    return not issues(text)
