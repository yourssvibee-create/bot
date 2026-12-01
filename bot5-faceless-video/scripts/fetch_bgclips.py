"""Pre-fetch background clips for every niche into assets/bgclips/<slug>/.

Run once (and re-run to top up). Uses each niche's slug as the base
search query; add more queries via --extra.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_BOT_ROOT = _HERE.parent
sys.path.insert(0, str(_BOT_ROOT))

from src import config as _cfg  # noqa: F401
from shared.db import fetch_all
from shared.logging import get_logger
from src.visual.bgclips import fetch_bgclips

log = get_logger("bot5.fetch_bgclips")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-page", type=int, default=6)
    ap.add_argument("--extra", nargs="*", default=[], help="extra queries beyond the niche slug")
    args = ap.parse_args()

    rows = fetch_all("SELECT slug FROM bot5_niches")
    base = _BOT_ROOT / "assets" / "bgclips"
    for n in rows:
        out_dir = base / n["slug"]
        queries = [n["slug"]] + args.extra
        for q in queries:
            paths = fetch_bgclips(q, out_dir, per_page=args.per_page)
            log.info("niche=%s q=%s have=%d", n["slug"], q, len(paths))
    return 0


if __name__ == "__main__":
    sys.exit(main())
