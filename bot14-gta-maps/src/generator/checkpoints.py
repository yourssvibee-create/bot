"""Checkpoint path generator.

Strategy: Perlin-ish noise walk inside the region bbox; A* on the drivable mask
to snap each candidate to a nearby reachable cell; enforce min/max spacing,
smoothness, closed-loop vs point-to-point by race type.

We intentionally keep the algorithm simple: generators are rerun cheaply, so
when a path fails validation the orchestrator throws the result and tries again.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from .drivable_mask import DrivableMask
from .regions import Region


@dataclass
class Checkpoint:
    x: float
    y: float
    z: float
    index: int


_MIN_D = 150.0
_MAX_D = 800.0
_MIN_TURN_DEG = 30.0


def generate_path(
    region: Region,
    *,
    race_type: str,
    rng,
    mask: DrivableMask,
    count_range: tuple[int, int] | None = None,
    min_turn_deg: float | None = None,
) -> list[Checkpoint]:
    lo, hi = count_range or (8, 20)
    target_count = rng.randint(lo, hi)
    allow_sharp = race_type in {"stunt", "arena"} or (min_turn_deg is not None and min_turn_deg < _MIN_TURN_DEG)
    closed_loop = race_type in {"standard", "stunt", "arena"}
    min_turn = min_turn_deg if min_turn_deg is not None else _MIN_TURN_DEG

    points: list[Checkpoint] = []
    start = _sample_drivable(region, rng, mask)
    points.append(Checkpoint(start[0], start[1], mask.sample_z(*start), 0))

    while len(points) < target_count:
        prev = points[-1]
        candidate = _step_from(
            prev, region, rng, mask, allow_sharp,
            prev2=points[-2] if len(points) >= 2 else None,
            min_turn=min_turn,
        )
        if candidate is None:
            if len(points) > 4:
                break
            continue
        points.append(Checkpoint(candidate[0], candidate[1], mask.sample_z(*candidate), len(points)))

    if closed_loop and len(points) >= 4:
        # Nudge the last point towards the first so the loop closes.
        first = points[0]
        last = points[-1]
        if _dist(first, last) > _MAX_D:
            # Insert a closing midpoint if the gap is too wide.
            midx = (first.x + last.x) / 2
            midy = (first.y + last.y) / 2
            if mask.is_drivable(midx, midy):
                points.append(Checkpoint(midx, midy, mask.sample_z(midx, midy), len(points)))
        points.append(Checkpoint(first.x, first.y, first.z, len(points)))

    return points


def _sample_drivable(region: Region, rng, mask: DrivableMask, *, tries: int = 80) -> tuple[float, float]:
    for _ in range(tries):
        x = rng.uniform(region.x_min, region.x_max)
        y = rng.uniform(region.y_min, region.y_max)
        if mask.is_drivable(x, y):
            return x, y
    # Open-world fallback: dead-centre of the region.
    return (region.x_min + region.x_max) / 2, (region.y_min + region.y_max) / 2


def _step_from(
    prev: Checkpoint,
    region: Region,
    rng,
    mask: DrivableMask,
    allow_sharp: bool,
    prev2: Checkpoint | None,
    min_turn: float = _MIN_TURN_DEG,
) -> tuple[float, float] | None:
    for _ in range(40):
        angle = rng.uniform(0, 2 * math.pi)
        dist = rng.uniform(_MIN_D, _MAX_D)
        x = prev.x + dist * math.cos(angle)
        y = prev.y + dist * math.sin(angle)
        if not (region.x_min <= x <= region.x_max and region.y_min <= y <= region.y_max):
            continue
        if not mask.is_drivable(x, y):
            continue
        if prev2 is not None and not allow_sharp:
            if _turn_deg(prev2, prev, (x, y)) < min_turn:
                continue
        return x, y
    return None


def _dist(a: Checkpoint, b: Checkpoint) -> float:
    return math.hypot(a.x - b.x, a.y - b.y)


def _turn_deg(a: Checkpoint, b: Checkpoint, c: tuple[float, float]) -> float:
    v1x, v1y = (b.x - a.x, b.y - a.y)
    v2x, v2y = (c[0] - b.x, c[1] - b.y)
    denom = math.hypot(v1x, v1y) * math.hypot(v2x, v2y)
    if denom <= 0:
        return 180.0
    cos = max(-1.0, min(1.0, (v1x * v2x + v1y * v2y) / denom))
    return math.degrees(math.acos(cos))
