"""Weighted-random personality picker.

Weights live on each Personality; this module just does the draw. An env
override (BOT14_FORCE_PERSONALITY=troll) short-circuits the draw — handy for
the first manual review pass.
"""
from __future__ import annotations

import random

from src import config as _cfg

from .personalities import REGISTRY, Personality, by_name


def pick(*, rng: random.Random | None = None) -> Personality:
    forced = _cfg.get("BOT14_FORCE_PERSONALITY")
    if forced and not _cfg.is_placeholder(forced):
        return by_name(forced.strip())
    r = rng or random
    weights = [p.weight for p in REGISTRY]
    return r.choices(REGISTRY, weights=weights, k=1)[0]


__all__ = ["pick"]
