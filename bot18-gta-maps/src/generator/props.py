"""Prop placement for stunt / gta_race / arena types.

Prop IDs are drawn from a small hand-curated catalog; real Content Creator
imports use Rockstar's 200+ catalog and each ID is a stable hash.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .checkpoints import Checkpoint


@dataclass
class Prop:
    prop_id: str
    x: float
    y: float
    z: float
    rotation_z: float


# Minimal catalog — expanded in later iterations. Each entry: (prop_id, placement_rule).
PROP_CATALOG = {
    "ramp_small":   {"spacing": 220, "vertical": 0.0, "types": ("stunt", "gta_race")},
    "ramp_large":   {"spacing": 350, "vertical": 0.0, "types": ("stunt",)},
    "loop_metal":   {"spacing": 500, "vertical": 0.0, "types": ("stunt",)},
    "boost_pad":    {"spacing": 180, "vertical": 0.0, "types": ("stunt", "gta_race")},
    "tube_wide":    {"spacing": 400, "vertical": 0.0, "types": ("stunt",)},
    "barrier_red":  {"spacing": 90,  "vertical": 0.0, "types": ("arena", "gta_race")},
}


def place_props(path: list[Checkpoint], *, race_type: str, rng) -> list[Prop]:
    if race_type not in {"stunt", "gta_race", "arena"}:
        return []
    out: list[Prop] = []
    for i in range(1, len(path)):
        a, b = path[i - 1], path[i]
        gap = _dist(a, b)
        pool = [p for p, meta in PROP_CATALOG.items() if race_type in meta["types"]]
        if not pool:
            continue
        pid = rng.choice(pool)
        spacing = PROP_CATALOG[pid]["spacing"]
        if gap < spacing * 0.6:
            continue
        mid_x = (a.x + b.x) / 2
        mid_y = (a.y + b.y) / 2
        mid_z = (a.z + b.z) / 2
        rot = _angle_deg(a, b)
        out.append(Prop(pid, mid_x, mid_y, mid_z, rot))
    return out


def _dist(a: Checkpoint, b: Checkpoint) -> float:
    import math
    return math.hypot(a.x - b.x, a.y - b.y)


def _angle_deg(a: Checkpoint, b: Checkpoint) -> float:
    import math
    return math.degrees(math.atan2(b.y - a.y, b.x - a.x))
