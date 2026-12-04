"""Bot 17 end-to-end smoke test (10 checks).

Run from bot17-drop-service/ with a populated .env:

    poetry run pytest tests/smoke_test.py -v

Each check skips (does not fail) when the corresponding credential is a
TODO_ placeholder, so the suite turns green progressively as the operator
provisions secrets.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
_BOT_ROOT = _HERE.parent
sys.path.insert(0, str(_BOT_ROOT))
sys.path.insert(0, str(_BOT_ROOT.parent))  # for `shared`

# Importing src.config fires load_env + require_bot_id({"bot17"}).
from src import config  # noqa: E402
from shared.config import is_placeholder  # noqa: E402


# ── 1. env loaded ───────────────────────────────────────────────────────
def test_env_loaded():
    assert os.environ.get("BOT_ID") == "bot17"
    for key in ("DATABASE_URL", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"):
        if is_placeholder(os.environ.get(key)):
            pytest.skip(f"{key} is still a placeholder")
        assert os.environ.get(key), f"missing: {key}"


# ── 2. supabase reachable ───────────────────────────────────────────────
def test_supabase_connection():
    if is_placeholder(os.environ.get("DATABASE_URL")):
        pytest.skip("DATABASE_URL placeholder")
    from shared.db import fetch_one

    row = fetch_one("SELECT 1 AS one")
    assert row and row["one"] == 1


# ── 3. bot17 tables migrated ────────────────────────────────────────────
def test_bot17_tables_exist():
    if is_placeholder(os.environ.get("DATABASE_URL")):
        pytest.skip("DATABASE_URL placeholder")
    from shared.db import fetch_all

    rows = fetch_all(
        """
        SELECT table_name FROM information_schema.tables
         WHERE table_schema='public' AND table_name LIKE 'bot17_%'
        """
    )
    names = {r["table_name"] for r in rows}
    expected = {
        "bot17_prospects", "bot17_outreach", "bot17_orders", "bot17_briefs",
        "bot17_freelancer_bench", "bot17_assignments", "bot17_qa_results",
        "bot17_deliveries", "bot17_payouts", "bot17_disputes", "bot17_review_queue",
    }
    missing = expected - names
    assert not missing, f"missing tables: {missing}. Apply sql/001_bot17_schema.sql."


# ── 4. kill switches default OFF ────────────────────────────────────────
def test_kill_switches_default_off():
    # Even with real creds, listing+payout must default to false.
    assert config.listing_live() is False or os.environ.get("BOT17_LISTING_LIVE") == "true"
    assert config.payout_live() is False or os.environ.get("BOT17_PAYOUT_LIVE") == "true"


# ── 5. placeholder guard blocks live without creds ──────────────────────
def test_placeholder_guard_catches_todos():
    from src.validators import placeholder_guard

    # Force listing_live=true transiently and check that the guard raises.
    original = os.environ.get("BOT17_LISTING_LIVE")
    os.environ["BOT17_LISTING_LIVE"] = "true"
    # Plant a known placeholder for a required var
    original_stripe = os.environ.get("BOT17_STRIPE_WEBHOOK_SECRET")
    os.environ["BOT17_STRIPE_WEBHOOK_SECRET"] = "TODO_PLACEHOLDER"
    try:
        with pytest.raises(PermissionError):
            placeholder_guard.assert_ok()
    finally:
        if original is None:
            os.environ.pop("BOT17_LISTING_LIVE", None)
        else:
            os.environ["BOT17_LISTING_LIVE"] = original
        if original_stripe is None:
            os.environ.pop("BOT17_STRIPE_WEBHOOK_SECRET", None)
        else:
            os.environ["BOT17_STRIPE_WEBHOOK_SECRET"] = original_stripe


# ── 6. anti-pillar flags banned phrases ─────────────────────────────────
def test_anti_pillar_flags_banned_phrases():
    from src.validators import anti_pillar_check

    bad = "Our cutting-edge, world-class solution is a game-changer."
    assert not anti_pillar_check.is_ok(bad)
    good = "We edit 8 videos a month. 2-day turnaround. Real editor."
    assert anti_pillar_check.is_ok(good)


# ── 7. simhash dedupe wires up ──────────────────────────────────────────
def test_simhash_import_and_hash():
    try:
        import simhash  # noqa: F401
    except ImportError:
        pytest.skip("simhash not installed — run `poetry install`")
    from src.dedup import simhash_check

    h1 = simhash_check._hash("edit 8 videos a month for $1497")
    h2 = simhash_check._hash("edit 8 videos a month for $1497 ")
    assert simhash_check._hamming(h1, h2) < simhash_check.HAMMING_BLOCK


# ── 8. stripe price_ids parse without crashing ──────────────────────────
def test_stripe_price_ids_parse():
    ids = config.stripe_price_ids()
    assert isinstance(ids, dict)


# ── 9. orchestrator entrypoints wired ───────────────────────────────────
def test_orchestrator_commands_registered():
    from src.orchestrator import COMMANDS

    assert set(COMMANDS) == {
        "discover", "outreach", "intake_poll", "qa_poll",
        "weekly_digest", "monthly_payout",
    }


# ── 10. telegram reachable (optional) ───────────────────────────────────
def test_telegram_can_send_or_skip():
    if is_placeholder(os.environ.get("TELEGRAM_BOT_TOKEN")):
        pytest.skip("TELEGRAM_BOT_TOKEN placeholder")
    if is_placeholder(os.environ.get("TELEGRAM_CHAT_ID")):
        pytest.skip("TELEGRAM_CHAT_ID placeholder")
    from shared.telegram import send_message

    # Just make the call — tenacity gives up quickly if misconfigured.
    r = send_message("Bot 17 smoke test — ignore.")
    assert r.get("ok") or r.get("result"), r
