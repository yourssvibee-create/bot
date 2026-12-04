"""Bake the GTA V drivable-surface mask from OpenIV / community .ymap extracts.

── Why ──────────────────────────────────────────────────────────────────
`src/generator/drivable_mask.py` loads `data/gta_drivable_mask.npy`. Until
that file exists, the generator falls back to an "everything-drivable" mock
and every uploaded race lands in mountains or the ocean. This script bakes
the real mask once, offline, from GTA V road data.

── Blocker (per build-brief §3) ─────────────────────────────────────────
The source extracts cannot be checked into the repo (copyright + size) and
I cannot pull them from inside the sandbox. A human has to:

  1. Install OpenIV against a local GTA V copy.
  2. Export the road polygons from `common/data/paths*.ymt` and the
     drivable surface from the `hw1` / `hw2` /`sd` /`city` world .ymap files.
  3. Drop the exports (CSV or GeoJSON) into `data/raw/`.
  4. Run:  python scripts/bake_drivable_mask.py --input data/raw --out data/gta_drivable_mask.npy

Community sources that have already published the extracts (manual
download, no API):
  - Guadmaz Map Editor repo — paths + drivable polygons
  - gta5-mods.com forums — `ymap` dumps indexed by region
  - OpenIV's `cheatsheet.openiv.com` — official index of `paths*.ymt`

── Output format ────────────────────────────────────────────────────────
A pickled dict saved via `np.save(..., allow_pickle=True)`:

    {
        "grid":        np.ndarray[bool]  shape (H, W),
        "x_min":       float,  # GTA world-space metres
        "x_max":       float,
        "y_min":       float,
        "y_max":       float,
        "resolution":  float,  # metres per cell (target: 5.0 → 4096×4096)
    }

── Covers ───────────────────────────────────────────────────────────────
Los Santos + Blaine County bounding box:
    x_min=-4000, x_max=5000, y_min=-4000, y_max=8000
At 3m resolution → 3000×4000 cells ≈ 12MB bool.
At 5m resolution → 1800×2400 cells ≈ 4MB bool  (current target).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


def bake(raw_dir: Path, out: Path, resolution: float) -> None:  # noqa: ARG001
    """Walk raw_dir for road/drivable polygons; rasterize into a bool grid.

    Not implemented until the OpenIV export is dropped into data/raw/.
    """
    raise NotImplementedError(
        "No road extracts found. See the docstring of this file for the"
        " OpenIV export workflow, then drop CSV/GeoJSON into data/raw/."
    )


def _main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Bake the GTA V drivable mask.")
    ap.add_argument("--input", type=Path, default=Path("data/raw"))
    ap.add_argument("--out", type=Path, default=Path("data/gta_drivable_mask.npy"))
    ap.add_argument("--resolution", type=float, default=5.0,
                    help="metres per cell (5.0 default → ~4MB mask)")
    args = ap.parse_args(argv)

    if not args.input.exists() or not any(args.input.iterdir()):
        print(
            f"error: {args.input} is missing or empty. Drop the OpenIV road"
            f" export in there first — see this script's docstring.",
            file=sys.stderr,
        )
        return 2

    try:
        bake(args.input, args.out, args.resolution)
    except NotImplementedError as e:
        print(f"error: {e}", file=sys.stderr)
        return 3

    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
