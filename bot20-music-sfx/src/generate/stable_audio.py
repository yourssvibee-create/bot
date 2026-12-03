"""Stable Audio Open API client — short-form SFX + loops."""
from __future__ import annotations

from pathlib import Path

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from shared.db import execute, fetch_all
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot20.generate.stable_audio")

_AUDIO_DIR = Path("artifacts/audio/stable_audio")
_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
_API = "https://api.stability.ai/v2beta/audio/generation"


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=2, max=15))
def _generate(prompt: str, *, duration: int = 30) -> bytes:
    key = _cfg.get("BOT20_STABLE_AUDIO_API_KEY", required=True)
    r = httpx.post(
        _API,
        headers={"Authorization": f"Bearer {key}", "Accept": "audio/wav"},
        files={"prompt": (None, prompt), "duration": (None, str(duration)), "output_format": (None, "wav")},
        timeout=90,
    )
    r.raise_for_status()
    return r.content


def generate_stable_audio_batch(limit: int | None = None) -> int:
    if not _cfg.has_stable_audio():
        log.info("stable_audio key missing; skipping")
        return 0
    cap = limit or _cfg.stable_audio_per_day()
    concepts = fetch_all(
        """
        SELECT id, title, bpm_target, genre, mood
        FROM bot20_concepts
        WHERE status = 'scored' AND total_score >= %s
        ORDER BY total_score DESC LIMIT %s
        """,
        (_cfg.min_total_score(), cap),
    )
    built = 0
    for c in concepts:
        prompt = f"{c.get('mood') or ''} {c.get('genre') or ''} audio loop, {c['title']}, "
        prompt += f"{c.get('bpm_target') or 110} bpm, royalty-free, clean mix"
        try:
            data = _generate(prompt.strip(), duration=30)
        except Exception as e:  # noqa: BLE001
            log.warning("stable_audio failed %s: %s", c["title"], e)
            continue
        path = _AUDIO_DIR / f"{c['id']}.wav"
        path.write_bytes(data)
        execute(
            """
            INSERT INTO bot20_tracks (concept_id, title, generator, prompt, audio_path,
                                      duration_s, bpm, description)
            VALUES (%s, %s, 'stable_audio', %s, %s, 30, %s, %s)
            """,
            (
                c["id"], c["title"], prompt.strip(), str(path), c.get("bpm_target"),
                f"{c.get('mood') or ''} {c.get('genre') or ''}".strip(),
            ),
        )
        execute("UPDATE bot20_concepts SET status = 'generated' WHERE id = %s", (c["id"],))
        built += 1
    return built
