"""Troll preset — narrow ramps over water, impossible turns, invisible walls.

Highest-comedy builds; motorcycles / sports cars. Prop placement is dense and
leans on invisible barriers that turn turns into guesses.
"""
from __future__ import annotations

from .base import Personality

TROLL = Personality(
    name="troll",
    weight=0.40,
    vehicle_pool=("Motorcycle", "Sports", "Super"),
    # ramp_small / boost_pad / barrier_red are in PROP_CATALOG today;
    # invisible_wall / narrow_ramp will join when the catalog expands.
    prop_pool=("ramp_small", "boost_pad", "barrier_red", "invisible_wall", "narrow_ramp"),
    path_style="single",
    checkpoint_count_range=(10, 18),
    min_turn_deg_override=15.0,   # allow nasty turns
    prop_density=0.55,            # pack props tightly
    description="Narrow ramps over water, impossible turns, invisible walls.",
    extras={"force_checkpoint_at_prop_exit": True},
)
