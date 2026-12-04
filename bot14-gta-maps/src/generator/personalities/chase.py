"""Chase preset — one runner on a long path, hunters spawn every 400m.

Runner gets a fast bike; hunters get mixed armed vehicles. Props are cover
objects and weapon pickups, not stunt ramps.
"""
from __future__ import annotations

from .base import Personality

CHASE = Personality(
    name="chase",
    weight=0.30,
    # First entry is the runner's class; hunters pick from the rest.
    vehicle_pool=("Motorcycle", "Muscle", "SUVs", "Offroad"),
    prop_pool=("barrier_red", "cover_crate", "weapon_pickup"),
    path_style="hunter_runner",
    checkpoint_count_range=(14, 20),
    min_turn_deg_override=25.0,
    prop_density=1.1,
    description="One runner, rest are armed hunters.",
    extras={"hunter_spawn_every_m": 400, "runner_vehicle_index": 0},
)
