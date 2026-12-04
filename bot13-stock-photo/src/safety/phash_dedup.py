"""Perceptual-hash dedup for rendered Flux images.

Marketplaces downrank near-duplicates aggressively. Generating 50-200
images/day in the same niches means pHash collisions within weeks even
when prompts differ. This gate catches image-level similarity the prompt
regex misses.

Flow:
  1. Compute 64-bit pHash of the rendered PNG (DCT on 8x8 of a 32x32
     low-pass of the grayscale image — standard imagehash).
  2. Fetch the last PHASH_WINDOW_DAYS of our own images' hashes.
  3. If min Hamming distance <= HAMMING_FLOOR, reject as duplicate.

Store the hash on pass so future images dedup against it.

Dependency: `imagehash` + `Pillow`. If either is missing, degrade to
PASS with a note so humans see it in the approval queue.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from shared.db import execute, fetch_all
from shared.logging import get_logger

log = get_logger("bot13.phash")

PHASH_WINDOW_DAYS = 180
HAMMING_FLOOR = 6  # <=6 bits different out of 64 = near-duplicate


@dataclass
class DedupResult:
    ok: bool
    phash: str | None
    nearest_id: int | None
    nearest_distance: int | None
    notes: str


def _compute_phash(asset_path: str | Path) -> str | None:
    try:
        import imagehash  # type: ignore
        from PIL import Image  # type: ignore
    except ImportError:
        return None
    img = Image.open(str(asset_path))
    return str(imagehash.phash(img))


def _hamming(a: str, b: str) -> int:
    # imagehash returns hex; compare as ints.
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def check(asset_path: str | Path) -> DedupResult:
    phash = _compute_phash(asset_path)
    if phash is None:
        return DedupResult(True, None, None, None, "imagehash_unavailable")

    rows = fetch_all(
        """
        SELECT id, phash
          FROM bot13_image_hashes
         WHERE created_at > now() - make_interval(days => %s)
           AND phash IS NOT NULL
        """,
        (PHASH_WINDOW_DAYS,),
    )
    best_id, best_dist = None, 64
    for r in rows:
        d = _hamming(phash, r["phash"])
        if d < best_dist:
            best_id, best_dist = r["id"], d

    if best_id is not None and best_dist <= HAMMING_FLOOR:
        return DedupResult(False, phash, best_id, best_dist,
                           f"near_duplicate_of_id={best_id} dist={best_dist}")
    return DedupResult(True, phash, best_id, best_dist, "")


def record(*, image_id: int, phash: str | None) -> None:
    if not phash:
        return
    execute(
        """
        INSERT INTO bot13_image_hashes (image_id, phash)
             VALUES (%s, %s)
        ON CONFLICT (image_id) DO UPDATE SET phash = EXCLUDED.phash
        """,
        (image_id, phash),
    )
