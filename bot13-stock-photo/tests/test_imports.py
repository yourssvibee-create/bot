"""Smoke-level import tests. Guarantees every module parses + boots the
require_bot_id guard without requiring network, DB, or credentials.

Runs under pytest with BOT_ID=bot13 in the env.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("BOT_ID", "bot13")
os.environ.setdefault("DATABASE_URL", "postgres://placeholder")

_REPO_ROOT = Path(__file__).resolve().parents[2]
_BOT_ROOT = Path(__file__).resolve().parents[1]
for p in (str(_REPO_ROOT), str(_BOT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)


def test_config_loads():
    from src import config as cfg
    assert cfg.CATEGORIES == ("business", "lifestyle", "isolated", "abstract", "concept")
    assert cfg.ANGLES == ("hero", "wide", "flatlay", "conceptual")
    caps = cfg.platform_caps()
    assert set(caps) == {"adobe", "shutterstock", "freepik", "pond5"}


def test_prompts_fallback():
    from src.prompts.generator import _fallback, PALETTES, ANGLE_INSTRUCTIONS
    assert "warm-neutral" in PALETTES
    assert "hero" in ANGLE_INSTRUCTIONS
    out = _fallback("Remote team collaboration", "hero", "warm-neutral", PALETTES["warm-neutral"])
    assert "no logos" in out


def test_metadata_fallback():
    from src.metadata.generator import _fallback, _clean_keywords
    m = _fallback("AI cybersecurity", "concept", "hero", "cool-neutral", note="unit")
    assert len(m.keywords) >= 25
    assert len(m.title) <= 100
    kws = _clean_keywords(["Nike", "ai", "#cyber", "AI", "x" * 60], "AI", "hero", "cool")
    assert "nike" in kws
    assert "cyber" in kws
    assert all(len(k) <= 40 for k in kws)


def test_safety_banned():
    from src.safety.checker import _BANNED_RE
    assert _BANNED_RE.search("Nike runners on a track")
    assert not _BANNED_RE.search("Faceless runner on a track")


def test_orchestrator_commands_registered():
    from src.orchestrator import _COMMANDS
    for required in ("research", "render", "approve_batch", "upload",
                     "promote", "royalties", "weekly_digest", "smoke"):
        assert required in _COMMANDS


def test_uploader_stubs_dry_run():
    from src.uploaders import adobe, shutterstock, freepik, pond5
    for mod in (adobe, shutterstock, freepik, pond5):
        r = mod.upload({"id": 1, "asset_path": "x.png", "title": "t", "keywords": ["k"]})
        assert r.ok is True
        assert r.dry_run is True
