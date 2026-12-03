"""Flux-generated preview card for an approval Telegram message."""
from __future__ import annotations

from pathlib import Path

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot18.preview")

_FLUX_URL = "https://api.bfl.ml/v1/flux-pro-1.1"
PREVIEW_DIR = Path("artifacts/previews")
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=2, max=15))
def _submit_prompt(prompt: str) -> bytes:
    key = _cfg.get("BOT18_FLUX_API_KEY", required=True)
    r = httpx.post(
        _FLUX_URL,
        headers={"x-key": key},
        json={"prompt": prompt, "aspect_ratio": "16:9", "output_format": "jpeg"},
        timeout=120,
    )
    r.raise_for_status()
    poll_url = (r.json() or {}).get("polling_url")
    if not poll_url:
        raise RuntimeError("no polling_url from flux")
    for _ in range(40):
        poll = httpx.get(poll_url, headers={"x-key": key}, timeout=20).json()
        if poll.get("status") == "Ready":
            sample_url = ((poll.get("result") or {}).get("sample"))
            if not sample_url:
                raise RuntimeError("flux missing sample url")
            img = httpx.get(sample_url, timeout=60)
            img.raise_for_status()
            return img.content
        import time
        time.sleep(3)
    raise RuntimeError("flux timeout")


def build_preview(map_id: str) -> str | None:
    if not _cfg.has_flux():
        log.info("flux key missing; skipping preview %s", map_id)
        return None
    row = fetch_one(
        "SELECT title, race_type, region, vehicle_class, time_of_day, weather "
        "FROM bot18_maps WHERE id = %s",
        (map_id,),
    )
    if not row:
        return None
    prompt = (
        f"GTA 5 map thumbnail, cinematic, {row['race_type']} race through {row['region']}, "
        f"{row['vehicle_class']} class, {row['time_of_day']} {row['weather']}, neon signage, "
        f"wide aspect, Rockstar official style"
    )
    try:
        data = _submit_prompt(prompt)
    except Exception as e:  # noqa: BLE001
        log.warning("flux failed %s: %s", map_id, e)
        return None
    path = PREVIEW_DIR / f"{map_id}.jpg"
    path.write_bytes(data)
    execute("UPDATE bot18_maps SET preview_path = %s WHERE id = %s", (str(path), map_id))
    return str(path)
