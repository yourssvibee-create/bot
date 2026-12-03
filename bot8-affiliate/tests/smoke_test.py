"""Bot 8 end-to-end smoke test.

Run from bot8-affiliate/ with a populated .env:

    poetry run pytest tests/smoke_test.py -v

Each test is independent and skips (instead of failing) when the
corresponding credential is still a TODO_ placeholder — so the suite
turns green progressively as the operator provisions each secret.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
_BOT_ROOT = _HERE.parent
sys.path.insert(0, str(_BOT_ROOT))

# Importing src.config fires shared.config.load_env + require_bot_id({'bot8'}).
from src import config  # noqa: E402
from shared.config import is_placeholder  # noqa: E402


# ─── 1. env loaded ───────────────────────────────────────────────────────
def test_env_loaded():
    assert os.environ.get("BOT_ID") == "bot8"
    for key in ("DATABASE_URL", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"):
        assert os.environ.get(key), f"missing required env var: {key}"


# ─── 2. supabase reachable ───────────────────────────────────────────────
def test_supabase_connection():
    from shared.db import fetch_one
    row = fetch_one("SELECT 1 AS one")
    assert row and row["one"] == 1


# ─── 3. bot8_* tables exist ──────────────────────────────────────────────
def test_schema_applied():
    from shared.db import fetch_one
    for t in (
        "bot8_prospects", "bot8_outreach", "bot8_optouts", "bot8_affiliates",
        "bot8_conversions", "bot8_payments", "bot8_payouts", "bot8_rejected",
    ):
        row = fetch_one(
            "SELECT EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = %s) AS ok",
            (t,),
        )
        assert row and row["ok"], f"table missing: {t}"


# ─── 4. kill-switches default false ──────────────────────────────────────
def test_kill_switches_default_false():
    assert config.outreach_live() is False
    assert config.payout_live() is False


# ─── 5. Groq reachable (classifier smoke) ────────────────────────────────
def test_groq_classifier():
    if is_placeholder(os.environ.get("GROQ_API_KEY")):
        pytest.skip("GROQ_API_KEY not set")
    from src.llm import classify_reply
    assert classify_reply("Yes, sign me up!") == "yes"
    assert classify_reply("stop, not interested") == "no"


# ─── 6. code minter uniqueness ───────────────────────────────────────────
def test_code_minter():
    from src.onboard.code_minter import mint_code
    seen = set()
    for _ in range(5):
        c = mint_code("samplehandle")
        assert c not in seen
        seen.add(c)
        assert 6 <= len(c) <= 20


# ─── 7. scorer heuristic floor ───────────────────────────────────────────
def test_scorer_heuristic():
    from src.qualify.scorer import _heuristic_score
    s = _heuristic_score({"niche": "reputation", "follower_count": 10_000})
    assert 50 <= s <= 85


# ─── 8. dispatcher blocks when flag off ──────────────────────────────────
def test_dispatcher_refuses_when_flag_off():
    import src.outreach.dispatcher as d
    # payout_live and outreach_live default false — construct a minimal row
    with pytest.raises(PermissionError):
        d.dispatch_single("00000000-0000-0000-0000-000000000000")


# ─── 9. stripe connect — creds-gated ─────────────────────────────────────
def test_stripe_connect_creds_optional():
    from src import config as _cfg
    if not _cfg.has_stripe_connect():
        pytest.skip("BOT8_STRIPE_CONNECT_SECRET_KEY not set")
    import stripe
    stripe.api_key = os.environ["BOT8_STRIPE_CONNECT_SECRET_KEY"]
    # A read-only sanity call that doesn't create anything.
    acct = stripe.Account.list(limit=1)
    assert hasattr(acct, "data")


# ─── 10. webhook listener imports + HMAC verify ──────────────────────────
def test_webhook_hmac():
    import hashlib
    import hmac as _h
    from src.track.webhook_listener import _verify_hmac
    secret = "testsecret"
    body = b'{"ok":true}'
    sig = _h.new(secret.encode(), body, hashlib.sha256).hexdigest()
    assert _verify_hmac(body, sig, secret)
    assert not _verify_hmac(body, "bad", secret)
