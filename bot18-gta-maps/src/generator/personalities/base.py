"""Personality dataclass — a bundle of knobs the generator reads per map."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Personality:
    name: str
    weight: float
    vehicle_pool: tuple[str, ...]
    prop_pool: tuple[str, ...]
    path_style: str                      # "single" | "parallel" | "hunter_runner"
    checkpoint_count_range: tuple[int, int]
    min_turn_deg_override: float | None  # None → use race_type default
    prop_density: float                  # 1.0 default; <1 means closer packed
    description: str = ""
    extras: dict = field(default_factory=dict)
