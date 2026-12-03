"""Load the pre-baked GTA V drivable-surface mask.

The NumPy array is a 2D grid over (x, y) world-space; True means drivable road.
If the mask file is absent we fall back to an "always-drivable" mock so the
rest of the pipeline exercises end-to-end in CI.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np

from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot18.generator.mask")


@dataclass
class DrivableMask:
    grid: np.ndarray            # shape (H, W) bool
    x_min: float
    x_max: float
    y_min: float
    y_max: float
    resolution: float           # metres per cell

    def is_drivable(self, x: float, y: float) -> bool:
        if not (self.x_min <= x < self.x_max and self.y_min <= y < self.y_max):
            return False
        gx = int((x - self.x_min) / self.resolution)
        gy = int((y - self.y_min) / self.resolution)
        return bool(self.grid[gy, gx])

    def sample_z(self, x: float, y: float) -> float:
        """Placeholder: surface height isn't baked into the mask yet — assume 0."""
        return 0.0


@lru_cache(maxsize=1)
def load_mask() -> DrivableMask:
    path = _cfg.drivable_mask_path()
    if not path.exists():
        log.warning("drivable mask not found at %s — using open-world mock", path)
        return _mock()
    try:
        data = np.load(path, allow_pickle=True).item()
    except Exception as e:  # noqa: BLE001
        log.warning("drivable mask load failed (%s) — mock", e)
        return _mock()
    return DrivableMask(
        grid=np.asarray(data["grid"], dtype=bool),
        x_min=float(data["x_min"]),
        x_max=float(data["x_max"]),
        y_min=float(data["y_min"]),
        y_max=float(data["y_max"]),
        resolution=float(data.get("resolution", 5.0)),
    )


def _mock() -> DrivableMask:
    # 4000×8000 m world @ 5m cells; everything drivable.
    H, W = 1600, 800
    return DrivableMask(
        grid=np.ones((H, W), dtype=bool),
        x_min=-2000, x_max=2000,
        y_min=-4000, y_max=4000,
        resolution=5.0,
    )
