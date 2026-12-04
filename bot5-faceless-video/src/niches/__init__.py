"""Three niche voices — mysteries / stoicism / wealth.

Each niche publishes to 4 accounts (YT long + YT Shorts + TikTok + IG + FB)
with ZERO brand crossover. These modules hold the per-niche content
contracts; they never import from each other.
"""
from __future__ import annotations

from typing import Literal

Niche = Literal["mysteries", "stoicism", "wealth"]

NICHES: tuple[Niche, ...] = ("mysteries", "stoicism", "wealth")


def is_valid(slug: str) -> bool:
    return slug in NICHES


__all__ = ["NICHES", "Niche", "is_valid"]
