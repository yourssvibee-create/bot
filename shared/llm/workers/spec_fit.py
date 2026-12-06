"""Worker 1: does this task match the bot's declared scope?

Reads /bot_N/SKILL.md or BOT_SPEC.md. Caches parse results in memory.
Returns (passed, reason).
"""
from __future__ import annotations

import re
from pathlib import Path
from threading import Lock

_CACHE: dict[str, set[str]] = {}
_LOCK = Lock()

_BOT_DIRS = {
    "bot1": "bot1-intent-hijacker", "bot2": "bot2-social-factory",
    "bot3": "bot3-digital-products", "bot4": "bot4-dropship",
    "bot5": "bot5-faceless-video", "bot6": "bot6-clipping",
    "bot7": "bot7-maps-scraper", "bot8": "bot8-affiliate",
    "bot9": "bot9-newsletter", "bot10": "bot10-etsy-pod",
    "bot11": "bot11-fiverr", "bot12": "bot12-tiktok-shop",
    "bot13": "bot13-stock-photo", "bot14": "bot14-gta-maps",
    "bot15": "bot15-twitch-analytics", "bot16": "bot16-music-sfx",
    "bot17": "bot17-drop-service",
}


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _load_scope(bot_id: str) -> set[str]:
    with _LOCK:
        if bot_id in _CACHE:
            return _CACHE[bot_id]
    dirname = _BOT_DIRS.get(bot_id)
    if not dirname:
        return set()
    bot_dir = _repo_root() / dirname
    tasks: set[str] = set()
    for fname in ("SKILL.md", "BOT_SPEC.md", "README.md"):
        p = bot_dir / fname
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8", errors="ignore").lower()
        # Heuristic: harvest "task:", "tasks:", code-ticked words, and headers.
        for m in re.finditer(r"`([a-z0-9_\-]{3,40})`", text):
            tasks.add(m.group(1))
        for m in re.finditer(r"^\s*[-*]\s*([a-z0-9_\-]{3,40})\s*[:\-]", text, re.M):
            tasks.add(m.group(1))
    with _LOCK:
        _CACHE[bot_id] = tasks
    return tasks


def check(bot_id: str, task: str, **_kwargs) -> dict:
    scope = _load_scope(bot_id)
    task_norm = task.lower().strip()
    if not scope:
        # No spec found — permissive pass with a flag.
        return {"worker": "spec_fit", "verdict": "PASS",
                "reason": f"no scope file found for {bot_id}; permissive pass",
                "passed": True}
    if task_norm in scope:
        return {"worker": "spec_fit", "verdict": "PASS",
                "reason": f"task '{task_norm}' in scope", "passed": True}
    # Allow substring match on word boundaries so hook_gen matches a doc that
    # lists "hook_generation" or similar.
    for s in scope:
        if task_norm in s or s in task_norm:
            return {"worker": "spec_fit", "verdict": "PASS",
                    "reason": f"task '{task_norm}' ~ scope '{s}'", "passed": True}
    return {"worker": "spec_fit", "verdict": "FAIL",
            "reason": f"task '{task_norm}' not in {bot_id} scope", "passed": False}
