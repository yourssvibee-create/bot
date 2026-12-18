"""Virality-beat enforced script generator.

Routes LLM calls through shared.llm.pool.call() (provider rotation, key
pooling, soft/hard caps, 8-worker budget gate). Falls back to a
deterministic template-driven generator when the pool raises so dry-run
smoke tests work with zero credentials.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from typing import Literal

from shared.config import get, is_placeholder  # retained for callers elsewhere
from shared.llm import (
    LLMCappedError,
    LLMHardCappedError,
    LLMWasteRejectedError,
    call as llm_call,
)
from shared.logging import get_logger

log = get_logger("bot5.script")

Format = Literal["short", "longform"]

SHORT_BEATS = [
    ("hook", 3, "one-line attention grab, question or wild claim"),
    ("promise", 5, "tell viewer what they'll learn if they stay"),
    ("payoff", 35, "the actual content, 2-3 concrete beats"),
    ("cta", 5, "follow for more + comment prompt"),
]
LONGFORM_BEATS = [
    ("hook", 15, "cold-open with the most jaw-dropping fact"),
    ("context", 45, "set the stage, name the subject"),
    ("stakes", 60, "why it matters; what happens if ignored"),
    ("revelation", 150, "the main story, point-by-point"),
    ("deepening", 120, "lesser-known angle, expert quote or stat"),
    ("cta", 20, "subscribe + teaser for next video"),
]


@dataclass
class Beat:
    beat: str
    seconds: int
    text: str

    def to_json(self) -> dict:
        return asdict(self)


@dataclass
class Script:
    topic_title: str
    format: Format
    body: str
    beats: list[Beat]

    @property
    def word_count(self) -> int:
        return len(self.body.split())


def _template(topic: str, fmt: Format) -> Script:
    beats_def = SHORT_BEATS if fmt == "short" else LONGFORM_BEATS
    beats: list[Beat] = []
    for name, secs, hint in beats_def:
        if name == "hook":
            text = f"What if I told you {topic.lower()} isn't what you think?"
        elif name == "cta":
            text = "Follow for more. Comment the one thing that surprised you."
        else:
            text = f"[{name}] {hint} — about: {topic}."
        beats.append(Beat(beat=name, seconds=secs, text=text))
    body = "\n\n".join(b.text for b in beats)
    return Script(topic_title=topic, format=fmt, body=body, beats=beats)


def _pool_json(prompt: str, *, task: str, max_tokens: int) -> dict | None:
    """Call the shared pool and parse the response as JSON.

    Returns None on pool denial / gate rejection / parse failure so the
    caller can fall through to the template path. Never raises.
    """
    try:
        resp = llm_call(bot_id="bot5", task=task, prompt=prompt,
                        max_tokens=max_tokens, temperature=0.3)
    except (LLMCappedError, LLMHardCappedError, LLMWasteRejectedError) as e:
        log.warning("bot5 llm gated (%s): %s", task, e)
        return None
    except Exception as e:  # noqa: BLE001
        log.warning("bot5 llm failed (%s): %s", task, e)
        return None
    raw = (resp.text or "").strip()
    # Tolerate ```json fences.
    if raw.startswith("```"):
        raw = raw.strip("`").lstrip()
        if raw.lower().startswith("json"):
            raw = raw[4:].lstrip()
    try:
        obj = json.loads(raw)
        return obj if isinstance(obj, dict) else None
    except json.JSONDecodeError as e:
        log.warning("bot5 llm non-json (%s): %s", task, str(e)[:120])
        return None


def _llm(topic: str, fmt: Format) -> Script | None:
    beats_def = SHORT_BEATS if fmt == "short" else LONGFORM_BEATS
    schema_hint = ", ".join(f'"{b[0]}"' for b in beats_def)
    prompt = (
        f"You are a viral faceless-video scriptwriter. Topic: {topic}. "
        f"Format: {fmt}. Write beats {schema_hint}. Return JSON "
        f'{{"beats":[{{"beat":"hook","seconds":N,"text":"..."}}, ...]}}. '
        f"Each `text` is the exact words the narrator says. "
        f"Return ONLY valid JSON. No prose, no backticks."
    )
    try:
        out = _pool_json(prompt, task=f"script_draft_{fmt}", max_tokens=1200)
        if out is None:
            return None
        raw_beats = out.get("beats", []) if isinstance(out, dict) else []
        beats = [Beat(beat=b["beat"], seconds=int(b["seconds"]), text=str(b["text"])) for b in raw_beats]
        if {b.beat for b in beats} != {name for name, _, _ in beats_def}:
            log.warning("LLM missed beats; falling back to template")
            return None
        body = "\n\n".join(b.text for b in beats)
        return Script(topic_title=topic, format=fmt, body=body, beats=beats)
    except Exception as e:  # noqa: BLE001
        log.warning("LLM script failed: %s", e)
        return None


def generate_script(topic: str, fmt: Format = "short") -> Script:
    s = _llm(topic, fmt) or _template(topic, fmt)
    required = {name for name, _, _ in (SHORT_BEATS if fmt == "short" else LONGFORM_BEATS)}
    got = {b.beat for b in s.beats}
    if got != required:
        raise ValueError(f"script missing beats: want={required} got={got}")
    return s


# ─── Niche-aware path ───────────────────────────────────────────────────
# generate_script() above stays the default generic path for anything that
# doesn't yet know its niche. New callers should use generate_script_for_niche
# which threads the niche-specific prompt from src.niches.<niche>.

def _niche_prompt(niche: str, fmt: Format, topic: str) -> str:
    from src.niches import NICHES
    if niche not in NICHES:
        raise ValueError(f"unknown niche: {niche}")
    import importlib
    mod = importlib.import_module(f"src.niches.{niche}")
    tmpl = mod.LONGFORM_PROMPT if fmt == "longform" else mod.SHORT_PROMPT
    return tmpl.format(topic=topic)


def _llm_niche(niche: str, topic: str, fmt: Format) -> Script | None:
    beats_def = SHORT_BEATS if fmt == "short" else LONGFORM_BEATS
    base_prompt = _niche_prompt(niche, fmt, topic)
    prompt = base_prompt + "\n\nReturn ONLY valid JSON. No prose, no backticks."
    try:
        out = _pool_json(prompt, task=f"niche_script_{niche}_{fmt}", max_tokens=1600)
        if out is None:
            return None
        raw = out.get("beats", []) if isinstance(out, dict) else []
        beats = [Beat(beat=b["beat"], seconds=int(b["seconds"]), text=str(b["text"])) for b in raw]
        if {b.beat for b in beats} != {name for name, _, _ in beats_def}:
            log.warning("niche LLM missed beats (%s/%s); falling back", niche, fmt)
            return None
        body = "\n\n".join(b.text for b in beats)
        return Script(topic_title=topic, format=fmt, body=body, beats=beats)
    except Exception as e:  # noqa: BLE001
        log.warning("niche LLM script failed (%s): %s", niche, e)
        return None


def generate_script_for_niche(niche: str, topic: str, fmt: Format = "short") -> Script:
    """Generate a script using the per-niche prompt.

    Falls back to the generic template (same as `generate_script`) when the
    LLM is unavailable so dry-run and CI keep working without Groq creds.
    """
    s = _llm_niche(niche, topic, fmt) or _template(topic, fmt)
    required = {name for name, _, _ in (SHORT_BEATS if fmt == "short" else LONGFORM_BEATS)}
    got = {b.beat for b in s.beats}
    if got != required:
        raise ValueError(f"script missing beats: want={required} got={got}")
    return s


def script_to_db(script: Script, topic_id: str) -> str:
    """Insert script into bot5_scripts, returns new script id."""
    from shared.db import fetch_one

    row = fetch_one(
        """
        INSERT INTO bot5_scripts (topic_id, format, body, beats, word_count)
        VALUES (%s, %s, %s, %s, %s) RETURNING id
        """,
        (topic_id, script.format, script.body, json.dumps([b.to_json() for b in script.beats]), script.word_count),
    )
    return str(row["id"])
