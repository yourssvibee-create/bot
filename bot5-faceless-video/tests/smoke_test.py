"""Bot 5 end-to-end smoke test (10 checks, Bot 14 pattern).

Run from bot5-faceless-video/ with a populated .env:

    poetry run pytest tests/smoke_test.py -v

Each test is independent and skips (instead of failing) when the
corresponding credential or external service is unavailable — so the
suite turns green progressively as the operator provisions each secret.

All 10 must be green before Dec 10 launch.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
_BOT_ROOT = _HERE.parent
sys.path.insert(0, str(_BOT_ROOT))

from src import config  # noqa: E402 — fires require_bot_id({'bot5'})
from shared.config import is_placeholder  # noqa: E402


# ─── 1. env loaded ───────────────────────────────────────────────────────
def test_env_loaded():
    assert os.environ.get("BOT_ID") == "bot5"
    for key in ("DATABASE_URL", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"):
        if not os.environ.get(key):
            pytest.skip(f"missing optional env {key} — ok pre-Dec-10")


# ─── 2. kill switch defaults safe ────────────────────────────────────────
def test_kill_switch_default_false():
    assert config.posting_live_enabled() is False, "BOT5_POSTING_LIVE must default to false"


# ─── 3. require_bot_id guard refuses other bot ids ──────────────────────
def test_require_bot_id_guard():
    from shared.config import require_bot_id, EnvIsolationError

    # Save + swap
    saved = os.environ.get("BOT_ID")
    os.environ["BOT_ID"] = "bot11"
    try:
        with pytest.raises(EnvIsolationError):
            require_bot_id({"bot5"})
    finally:
        if saved is not None:
            os.environ["BOT_ID"] = saved


# ─── 4. supabase reachable (schema present) ─────────────────────────────
def test_supabase_schema():
    if is_placeholder(os.environ.get("DATABASE_URL")):
        pytest.skip("DATABASE_URL not set")
    from shared.db import fetch_one

    row = fetch_one(
        "SELECT to_regclass('bot5_niches') AS t, to_regclass('bot5_topics') AS t2, "
        "to_regclass('bot5_uploads') AS t3, to_regclass('bot5_metrics') AS t4"
    )
    assert row and row["t"] and row["t2"] and row["t3"] and row["t4"], (
        "run: poetry run python scripts/apply_migration.py"
    )


# ─── 5. script generator covers all beats ────────────────────────────────
def test_script_generator():
    from src.script import generate_script

    s = generate_script("why owls hunt at night", fmt="short")
    assert {b.beat for b in s.beats} == {"hook", "promise", "payoff", "cta"}
    assert s.word_count > 10


# ─── 6. virality gate green on a clean script ────────────────────────────
def test_virality_gate_green():
    from src.script import generate_script
    from src.gate import evaluate

    s = generate_script("ancient mysteries", fmt="short")
    total = sum(b.seconds for b in s.beats)
    r = evaluate([b.to_json() for b in s.beats], float(total), fmt="short", threshold=70)
    assert r.passed, f"gate failed: score={r.score} reasons={r.reasons}"


# ─── 7. virality gate rejects forbidden content ──────────────────────────
def test_virality_gate_rejects_forbidden():
    from src.gate import evaluate

    beats = [
        {"beat": "hook", "seconds": 5, "text": "crypto giveaway"},
        {"beat": "promise", "seconds": 5, "text": "learn fast"},
        {"beat": "payoff", "seconds": 40, "text": "ok"},
        {"beat": "cta", "seconds": 5, "text": "follow"},
    ]
    r = evaluate(beats, 55.0, fmt="short")
    assert not r.passed


# ─── 8. slide + SRT emit files ───────────────────────────────────────────
def test_visual_assembly(tmp_path: Path):
    from src.visual import make_beat_slide, burn_caption_srt

    slide = make_beat_slide("hook", "What if owls were secretly geniuses?", tmp_path / "slide.png")
    assert slide.exists() and slide.stat().st_size > 1000
    srt = burn_caption_srt(
        [
            {"beat": "hook", "seconds": 3, "text": "hi"},
            {"beat": "cta", "seconds": 5, "text": "bye"},
        ],
        tmp_path / "out.srt",
    )
    assert srt.exists() and "-->" in srt.read_text(encoding="utf-8")


# ─── 9. thumbnail factory produces variants ──────────────────────────────
def test_thumbnail_factory(tmp_path: Path):
    from src.thumbnail import make_thumbnail

    paths = make_thumbnail("Secret Origins of Modern Math", tmp_path, n=3)
    assert len(paths) == 3 and all(p.exists() and p.stat().st_size > 2000 for p in paths)


# ─── 10. approval handler registered its b5:* callbacks ─────────────────
def test_approval_registered():
    # Import side-effect registers callbacks on the shared registry.
    from src import approval_handler  # noqa: F401
    from shared.approval_poll_core import _CALLBACK_HANDLERS

    prefixes = {p for p, _ in _CALLBACK_HANDLERS}
    assert {"b5:ua:", "b5:ur:", "b5:ta:", "b5:tr:"}.issubset(prefixes)


# ─── 11. orchestrator + support modules importable ──────────────────────
def test_support_modules_importable():
    from src import orchestrator  # noqa: F401
    from src.visual import bgclips  # noqa: F401
    from src.publish import mobile  # noqa: F401
    # resilience glue should load without hitting the DB
    assert hasattr(mobile, "tiktok_upload")
    assert hasattr(mobile, "ig_reels_upload")


# ─── 12. workers/approval_poll.py knows about bot5 ──────────────────────
def test_workers_wired():
    worker = _BOT_ROOT.parent / "workers" / "approval_poll.py"
    text = worker.read_text(encoding="utf-8")
    assert '"bot5-faceless-video"' in text and '"bot5"' in text, (
        "workers/approval_poll.py must include bot5 in _HANDLER_MODULES"
    )


# ─── 13. niche seed config has exactly 3 niches ─────────────────────────
def test_niche_seed_shape():
    from src.orchestrator import _seed_config

    cfg = _seed_config()
    assert len(cfg) == 3
    for slug, body in cfg.items():
        for required in ("title", "voice_edge", "seeds", "subreddits"):
            assert required in body, f"{slug} missing {required}"
