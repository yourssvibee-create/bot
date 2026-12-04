"""Face-to-face preset — two parallel paths, racers aim at each other.

DaniRep signature. Motorcycles only; ramps that launch toward the opposing
lane. The pipeline treats path_style="parallel" by generating a primary path
then mirroring it across the start/end axis.
"""
from __future__ import annotations

from .base import Personality

FACE_TO_FACE = Personality(
    name="face_to_face",
    weight=0.30,
    vehicle_pool=("Motorcycle",),
    prop_pool=("ramp_small", "ramp_large", "boost_pad"),
    path_style="parallel",
    checkpoint_count_range=(8, 14),
    min_turn_deg_override=None,
    prop_density=0.75,
    description="Two parallel paths; racers launch toward each other.",
    extras={"mirror_axis": "start_end", "share_start_and_end": True},
)
