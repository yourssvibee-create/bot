"""Los Santos / Blaine County bounding boxes for the generator.

Coordinates are GTA V world-space (x, y). Z is sampled from the drivable mask at
checkpoint time so we don't need per-box height ranges here.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Region:
    name: str
    x_min: float
    x_max: float
    y_min: float
    y_max: float
    styles: tuple[str, ...]  # race types that fit this region well


REGIONS: tuple[Region, ...] = (
    Region("Airport",       -1600, -800,  -3100, -2300, ("standard", "stunt", "gta_race")),
    Region("Vinewood Hills", -400,   800,   400,  1100, ("standard", "stunt", "rally")),
    Region("Grove St",      -300,   300,  -2100, -1600, ("standard", "gta_race")),
    Region("Blaine County",  400,   2800, 2600,  7000, ("rally", "standard")),
    Region("Port",          -500,    900, -3000, -2400, ("standard", "gta_race", "arena")),
    Region("Downtown",      -400,    400,  -600,   400, ("stunt", "gta_race")),
    Region("Mt Chiliad",     150,    800,  5500,  6300, ("stunt", "rally")),
    Region("Sandy Shores",  1200,   2500, 3500,  4200, ("rally", "gta_race")),
)


def pick_region(race_type: str, *, rng) -> Region:
    candidates = [r for r in REGIONS if race_type in r.styles] or list(REGIONS)
    return rng.choice(candidates)
