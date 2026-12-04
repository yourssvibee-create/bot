"""Drivable-mask contract tests.

Two layers:

1. **Mock-shape invariants** — always run. The fallback mock from
   `drivable_mask._mock()` has to satisfy the invariants the pipeline
   expects (bool grid, resolution > 0, bbox non-empty, round-trip on
   `is_drivable` for an in-bbox point).

2. **Baked-mask truthing** — xfail until `data/gta_drivable_mask.npy`
   is baked by `scripts/bake_drivable_mask.py`. The brief (Task 1)
   requires 20 known road coords from Rockstar's own race catalog to
   read True and 20 known ocean/mountain coords to read False. The
   coord lists below are placeholders — swap them for truthed values
   once the OpenIV extract lands.
"""
from __future__ import annotations

import numpy as np
import pytest

from src import config as _cfg
from src.generator.drivable_mask import load_mask


# ── (1) Mock-shape invariants ───────────────────────────────────────────

def test_mask_grid_is_bool_2d():
    m = load_mask()
    assert isinstance(m.grid, np.ndarray)
    assert m.grid.dtype == np.bool_
    assert m.grid.ndim == 2


def test_mask_bbox_non_empty_and_resolution_positive():
    m = load_mask()
    assert m.x_max > m.x_min
    assert m.y_max > m.y_min
    assert m.resolution > 0


def test_mask_rejects_out_of_bbox():
    m = load_mask()
    assert m.is_drivable(m.x_min - 1, (m.y_min + m.y_max) / 2) is False
    assert m.is_drivable((m.x_min + m.x_max) / 2, m.y_max + 1) is False


def test_mask_returns_bool():
    m = load_mask()
    v = m.is_drivable((m.x_min + m.x_max) / 2, (m.y_min + m.y_max) / 2)
    assert isinstance(v, bool)


# ── (2) Baked-mask truthing — xfail until real mask exists ──────────────

# TODO(bot14): replace with 20 road coords pulled from Rockstar's own
# featured race catalog (any Stunt Race → export → checkpoint XYZ).
KNOWN_ROAD_COORDS: tuple[tuple[float, float], ...] = (
    # (x, y) — placeholders; truth before enabling.
    (-1150.0, -2700.0),  # Airport runway
    (   0.0,  -600.0),   # Downtown Alta St
    (  540.0,  -170.0),  # Pillbox Hill
    ( 1300.0, 3700.0),   # Sandy Shores Blvd
    ( 1850.0, 3650.0),   # Alamo Sea shore road
    ( -800.0, -2100.0),  # Elgin Ave by Grove St
    ( -250.0, -1700.0),  # Grove St
    (  200.0,  -800.0),  # Little Seoul
    ( 1950.0, 3100.0),   # Senora Fwy
    ( 1200.0, 2650.0),   # Panorama Dr
    ( -400.0,   180.0),  # Vinewood Blvd
    (  600.0,   140.0),  # Vinewood Hills S
    (  720.0,   700.0),  # Hollywood Hills
    (  150.0,  5900.0),  # Mt Chiliad trailhead
    ( -270.0, -2200.0),  # Davis Ave
    ( -900.0, -1100.0),  # Tataviam Mtns road
    (   40.0, -1850.0),  # Strawberry Ave
    (  800.0, -3000.0),  # LSIA Terminal Rd
    ( 2500.0, 4100.0),   # Sandy North exit
    ( 1450.0, 3900.0),   # Alamo Sea NW shore
)

# TODO(bot14): replace with 20 ocean/mountain/building coords (True =
# generator would spawn in water or clip a building).
KNOWN_NON_DRIVABLE_COORDS: tuple[tuple[float, float], ...] = (
    (-3800.0, -4000.0),  # Pacific Ocean SW
    ( 4500.0,  7500.0),  # Alamo Sea deep
    ( 3500.0, -3800.0),  # Pacific south
    (-3900.0,     0.0),  # Pacific west
    (-3800.0,  3500.0),  # Paleto Bay open water
    ( 2900.0,  6000.0),  # Mt Chiliad peak
    ( 1700.0,  5600.0),  # Mt Chiliad ridge
    ( -500.0,  5700.0),  # Mt Chiliad W face
    (-3500.0, -3000.0),  # offshore
    (-3000.0, -3500.0),  # offshore
    ( 3900.0,  5000.0),  # Mt Josiah
    (-2600.0,  2500.0),  # North Chumash rocks
    ( 3800.0, -3000.0),  # deep Pacific
    (-3600.0,  6500.0),  # Paleto cliffs
    (-3800.0,  7500.0),  # offshore north
    ( 2900.0,  3200.0),  # Sandy Shores dunes core
    ( 1000.0,  6900.0),  # Mt Chiliad NE face
    (-3200.0,  1900.0),  # Pacific W of Banham
    (  200.0,  7700.0),  # offshore N
    (-1400.0,  6700.0),  # Paleto cliffs E
)


def _real_mask_available() -> bool:
    return _cfg.drivable_mask_path().exists()


real_mask_only = pytest.mark.skipif(
    not _real_mask_available(),
    reason="data/gta_drivable_mask.npy not baked yet — see scripts/bake_drivable_mask.py",
)


@real_mask_only
def test_known_road_coords_all_drivable():
    m = load_mask()
    bad = [(x, y) for x, y in KNOWN_ROAD_COORDS if not m.is_drivable(x, y)]
    assert not bad, f"{len(bad)} 'road' coords read non-drivable: {bad[:5]}"


@real_mask_only
def test_known_non_drivable_coords_all_blocked():
    m = load_mask()
    bad = [(x, y) for x, y in KNOWN_NON_DRIVABLE_COORDS if m.is_drivable(x, y)]
    assert not bad, f"{len(bad)} 'ocean/mountain' coords read drivable: {bad[:5]}"
