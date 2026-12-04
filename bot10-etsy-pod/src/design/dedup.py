"""SimHash on perceptual image bytes + title. 60-day sliding window."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image
from simhash import Simhash

from shared.db import fetch_one

WINDOW_DAYS = 60


def image_hash(path: Path, size: int = 32) -> int:
    img = Image.open(path).convert("L").resize((size, size))
    bits = "".join("1" if p > 128 else "0" for p in img.getdata())
    return Simhash(bits).value


def title_hash(title: str) -> int:
    return Simhash(title.lower().split()).value


def is_duplicate(image_sh: int, title: str, *, hamming: int = 4) -> bool:
    cutoff = datetime.now(timezone.utc) - timedelta(days=WINDOW_DAYS)
    row = fetch_one(
        """
        select 1 from bot10_designs d
         where d.created_at > %s
           and d.simhash is not null
           and abs(d.simhash - %s) < %s
         limit 1
        """,
        (cutoff, image_sh, 1 << hamming),
    )
    return row is not None
