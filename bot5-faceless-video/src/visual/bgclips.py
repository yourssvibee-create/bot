"""Background clip sourcing for long-form video.

Pulls short royalty-free clips from Pixabay (PIXABAY_API_KEY reused from
bot2) into `assets/bgclips/<niche>/`. Idempotent: skips clips whose
filename already exists in the target folder.

Returns a list[Path] suitable for `render.render_longform`.
"""
from __future__ import annotations

from pathlib import Path

import httpx

from shared.config import get, is_placeholder
from shared.logging import get_logger

log = get_logger("bot5.visual.bgclips")


def fetch_bgclips(query: str, out_dir: Path, *, per_page: int = 6) -> list[Path]:
    """Download up to `per_page` clips matching `query`. Idempotent."""
    out_dir.mkdir(parents=True, exist_ok=True)
    key = get("PIXABAY_API_KEY")
    if is_placeholder(key):
        log.warning("PIXABAY_API_KEY not set; returning cached clips only")
        return sorted(out_dir.glob("*.mp4"))

    try:
        r = httpx.get(
            "https://pixabay.com/api/videos/",
            params={"key": key, "q": query, "per_page": per_page, "safesearch": "true"},
            timeout=20,
        )
        r.raise_for_status()
    except Exception as e:  # noqa: BLE001
        log.warning("pixabay search failed: %s", e)
        return sorted(out_dir.glob("*.mp4"))

    for hit in r.json().get("hits", []):
        vid = hit.get("videos", {}).get("medium") or hit.get("videos", {}).get("small")
        if not vid or "url" not in vid:
            continue
        name = f"{hit['id']}.mp4"
        path = out_dir / name
        if path.exists():
            continue
        try:
            with httpx.stream("GET", vid["url"], timeout=60) as resp:
                resp.raise_for_status()
                with path.open("wb") as fh:
                    for chunk in resp.iter_bytes():
                        fh.write(chunk)
        except Exception as e:  # noqa: BLE001
            log.warning("download failed id=%s: %s", hit.get("id"), e)
            path.unlink(missing_ok=True)
    return sorted(out_dir.glob("*.mp4"))
