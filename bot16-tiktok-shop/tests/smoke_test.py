"""Bot 16 smoke test — 10 checks, each skips on missing creds."""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

from src import config  # noqa: E402
from shared.config import is_placeholder  # noqa: E402


def test_env_loaded():
    assert os.environ.get("BOT_ID") == "bot16"
    for key in ("DATABASE_URL", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"):
        assert os.environ.get(key), f"missing env: {key}"


def test_supabase_connection():
    from shared.db import fetch_one
    r = fetch_one("SELECT 1 AS one")
    assert r and r["one"] == 1


def test_schema_applied():
    from shared.db import fetch_one
    for t in (
        "bot16_products", "bot16_affiliate_links", "bot16_videos",
        "bot16_accounts", "bot16_posts", "bot16_commissions", "bot16_rejected",
    ):
        r = fetch_one(
            "SELECT EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = %s) AS ok",
            (t,),
        )
        assert r and r["ok"], f"table missing: {t}"


def test_posting_live_defaults_false():
    assert config.posting_live() is False


def test_scorer_heuristic():
    from src.score.scorer import _heuristic
    s = _heuristic({"commission_absolute": 6.0, "orders_7d": 800, "creators_already_pushing": 10})
    assert 60 <= s <= 90


def test_blocked_category():
    from src.discover import _blocked
    assert _blocked("Military Grade Combat Knife")
    assert _blocked("CBD miracle cure drops")
    assert not _blocked("LED Desk Lamp USB Rechargeable")


def test_groq_available():
    if is_placeholder(os.environ.get("GROQ_API_KEY")):
        pytest.skip("GROQ_API_KEY not set")
    from src.llm import draft
    d = draft("Say the single word: ok", prefer="groq")
    assert d.text


def test_ftc_guard():
    from src.dispatch.scheduler import _assert_ftc
    _assert_ftc("Check this out #ad #tiktokshop")
    with pytest.raises(RuntimeError):
        _assert_ftc("Check this out no disclosure")


def test_posters_import():
    from src.dispatch import tiktok_poster, ig_poster, yt_shorts_poster, fb_reels_poster
    assert hasattr(tiktok_poster, "post")
    assert hasattr(ig_poster, "post")
    assert hasattr(yt_shorts_poster, "post")
    assert hasattr(fb_reels_poster, "post")


def test_scheduler_blocks_when_flag_off():
    import src.dispatch.scheduler as sch
    with pytest.raises(PermissionError):
        sch._dispatch_one(
            video={"product_id": "00000000-0000-0000-0000-000000000000", "video_path": "/tmp/none.mp4", "script": "hi"},
            account={"handle": "none"},
            platform="tiktok",
        )
