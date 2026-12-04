"""Map personalities — tune the generator's behaviour per map.

Each preset defines:
  - weight: picker weight (summed across all registered personalities)
  - vehicle_pool: vehicle classes this personality favours (overrides race_type default)
  - prop_pool: prop_ids this personality may place (subset/superset of PROP_CATALOG)
  - path_style: "single" | "parallel" | "hunter_runner"
  - checkpoint_count_range: (min, max) — tighter than the default 8..20
  - min_turn_deg_override: overrides the default 30° minimum (None = default)
  - prop_density: multiplier applied to default spacing (lower = more props)

The pipeline consults the personality for these knobs instead of the race_type
defaults. A race_type is still picked so metadata (lap_count, time_of_day…)
stays diverse.
"""
from __future__ import annotations

from .base import Personality
from .chase import CHASE
from .face_to_face import FACE_TO_FACE
from .troll import TROLL

REGISTRY: tuple[Personality, ...] = (TROLL, FACE_TO_FACE, CHASE)


def by_name(name: str) -> Personality:
    for p in REGISTRY:
        if p.name == name:
            return p
    raise KeyError(f"unknown personality: {name}")


__all__ = ["Personality", "REGISTRY", "by_name", "TROLL", "FACE_TO_FACE", "CHASE"]
