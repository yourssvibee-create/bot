"""Suno API client — 20 tracks/day, async job + poll for file URL."""
from __future__ import annotations

import time
from pathlib import Path

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot16.generate.suno")

_AUDIO_DIR = Path("artifacts/audio/suno")
_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
_SUNO = "https://api.suno.ai/v1"


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=2, max=20))
def _submit(prompt: str, *, tags: str) -> str:
    r = httpx.post(
        f"{_SUNO}/generate",
        headers={"Authorization": f"Bearer {_cfg.get('BOT16_SUNO_API_KEY', required=True)}"},
        json={"prompt": prompt, "tags": tags, "make_instrumental": True},
        timeout=60,
    )
    r.raise_for_status()
    return r.json()["id"]


def _poll(job_id: str, *, timeout_s: int = 240) -> dict | None:
    key = _cfg.get("BOT16_SUNO_API_KEY", required=True)
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        r = httpx.get(
            f"{_SUNO}/jobs/{job_id}",
            headers={"Authorization": f"Bearer {key}"},
            timeout=20,
        )
        if r.status_code == 200:
            j = r.json()
            if j.get("status") == "complete":
                return j
        time.sleep(6)
    return None


def generate_suno_batch(limit: int | None = None) -> int:
    if not _cfg.has_suno():
        log.info("suno key missing; skipping")
        return 0
    cap = limit or _cfg.suno_per_day()
    concepts = fetch_all(
        """
        SELECT id, title, bpm_target, genre, mood
        FROM bot16_concepts
        WHERE status = 'scored' AND total_score >= %s
        ORDER BY total_score DESC LIMIT %s
        """,
        (_cfg.min_total_score(), cap),
    )
    built = 0
    for c in concepts:
        prompt = f"{c.get('mood') or ''} {c.get('genre') or ''} instrumental, {c.get('bpm_target') or 110} bpm, {c['title']}"
        tags = ",".join(x for x in [c.get("genre"), c.get("mood"), "instrumental", "royalty-free"] if x)
        try:
            job_id = _submit(prompt.strip(), tags=tags)
        except Exception as e:  # noqa: BLE001
            log.warning("suno submit failed %s: %s", c["title"], e)
            continue
        result = _poll(job_id)
        if not result:
            log.warning("suno timeout %s", c["title"])
            continue
        audio_url = result.get("audio_url")
        if not audio_url:
            continue
        path = _AUDIO_DIR / f"{c['id']}.mp3"
        try:
            with httpx.stream("GET", audio_url, timeout=60) as resp:
                with path.open("wb") as fh:
                    for chunk in resp.iter_bytes():
                        fh.write(chunk)
        except Exception as e:  # noqa: BLE001
            log.warning("suno download failed %s: %s", c["title"], e)
            continue
        execute(
            """
            INSERT INTO bot16_tracks (concept_id, title, generator, prompt, audio_path,
                                      duration_s, bpm, description)
            VALUES (%s, %s, 'suno', %s, %s, %s, %s, %s)
            """,
            (
                c["id"], c["title"], prompt.strip(), str(path),
                result.get("duration"), c.get("bpm_target"),
                f"{c.get('mood') or ''} {c.get('genre') or ''}".strip(),
            ),
        )
        execute("UPDATE bot16_concepts SET status = 'generated' WHERE id = %s", (c["id"],))
        built += 1
    return built
