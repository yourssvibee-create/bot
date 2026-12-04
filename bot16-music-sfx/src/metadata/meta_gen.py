"""Enrich every QA-passed track with title/description/40 keywords/category."""
from __future__ import annotations

import json

from shared.db import execute, fetch_all
from shared.logging import get_logger

from src import llm

log = get_logger("bot16.metadata")


def generate_metadata(limit: int = 100) -> int:
    rows = fetch_all(
        "SELECT id, title, description, bpm, generator FROM bot16_tracks "
        "WHERE qa_passed = TRUE AND tags_jsonb IS NULL AND status = 'pending' LIMIT %s",
        (limit,),
    )
    done = 0
    for r in rows:
        try:
            payload = llm.score_json(_prompt(r))
        except Exception as e:  # noqa: BLE001
            log.warning("metadata failed %s: %s", r["title"], e)
            continue
        title = (payload.get("title") or r["title"])[:80]
        description = (payload.get("description") or "")[:900]
        tags = payload.get("keywords") or []
        if not isinstance(tags, list):
            tags = []
        tags = [str(t)[:30] for t in tags][:40]
        execute(
            """
            UPDATE bot16_tracks SET title = %s, description = %s, tags_jsonb = %s::jsonb
            WHERE id = %s
            """,
            (title, description, json.dumps({"keywords": tags, "category": payload.get("category")}), r["id"]),
        )
        done += 1
    return done


def _prompt(row: dict) -> str:
    return (
        "Return a JSON object with marketplace metadata for a royalty-free stock audio track. "
        f'Seed title: "{row["title"]}". Generator: {row["generator"]}. BPM: {row.get("bpm") or "unknown"}.\n'
        'Return exactly: {"title": "<=80 chars", "description": "<=900 chars", '
        '"keywords": ["<=40 tags"], "category": "<one AudioJungle category>"}'
    )
