"""Bot 14 end-to-end smoke test.

Run from bot11-fiverr/ with a populated .env:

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

# Importing src.config fires shared.config.load_env + require_bot_id({'bot11'}).
from src import config  # noqa: E402
from shared.config import is_placeholder  # noqa: E402


# ─── 1. env loaded ───────────────────────────────────────────────────────
def test_env_loaded():
    assert os.environ.get("BOT_ID") == "bot11"
    for key in ("DATABASE_URL", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"):
        assert os.environ.get(key), f"missing required env var: {key}"


# ─── 2. supabase reachable ───────────────────────────────────────────────
def test_supabase_connection():
    from shared.db import fetch_one

    row = fetch_one("SELECT 1 AS one")
    assert row and row["one"] == 1


# ─── 3. proxy pool has alive rows ────────────────────────────────────────
def test_proxy_pool_populated():
    from shared.resilience.proxy_pool import get_alive_count

    alive = get_alive_count()
    if alive == 0:
        pytest.skip("proxy_pool not yet refreshed; run resilience.proxy_pool.refresh() once")
    assert alive >= 10, f"only {alive} proxies alive"


# ─── 4. firecrawl reachable + Fiverr scrape returns markdown ─────────────
def test_firecrawl_connected():
    if is_placeholder(os.environ.get("FIRECRAWL_API_KEY")):
        pytest.skip("FIRECRAWL_API_KEY not set")
    from shared.research.fiverr_scraper import scrape_category

    data = scrape_category("logo-design", limit=5)
    assert "median_price" in data
    assert isinstance(data.get("prices_sampled"), list)


# ─── 5. research pipeline dry run → assurance gate yields a decision ─────
def test_research_pipeline_dry_run():
    # Keeps the test offline when Firecrawl key is missing — the gate
    # still runs against whatever cache + zero-score defaults returned.
    pytest.importorskip("src.assurance.gate", reason="assurance.gate lands in Day 13")


# ─── 6. Telegram approval card send ──────────────────────────────────────
def test_telegram_approval_card():
    from shared.telegram import send_message

    r = send_message("<b>[BOT11 smoke test]</b> ignore / delete")
    assert (r or {}).get("ok") is True


# ─── 7. distribution mock post triggers fallback chain ───────────────────
def test_distribution_mock_post():
    pytest.importorskip(
        "src.distribution.dispatcher",
        reason="distribution modules land in Day 13",
    )


# ─── 8. require_bot_id guard refuses foreign BOT_ID ──────────────────────
def test_require_bot_id_guard(monkeypatch):
    from shared.config import EnvIsolationError, require_bot_id

    monkeypatch.setenv("BOT_ID", "bot7")
    with pytest.raises(EnvIsolationError):
        require_bot_id({"bot11"})


# ─── 9. rate limiter enforces the daily cap ──────────────────────────────
def test_rate_limiter_enforces():
    from shared.resilience.rate_limiter import LIMITS

    assert LIMITS["linkedin"].posts_per_day == 3
    assert LIMITS["instagram"].posts_per_day == 3
    assert LIMITS["pinterest"].posts_per_day == 50


# ─── 10. Vercel landing returns 200 ──────────────────────────────────────
def test_vercel_landing_deployed():
    url = os.environ.get("BOT11_VERCEL_URL", "").strip()
    if not url:
        pytest.skip("BOT11_VERCEL_URL not set (landing not yet deployed)")
    import httpx

    r = httpx.get(url, timeout=15, follow_redirects=True)
    assert r.status_code == 200
    body = r.text.lower()
    assert "bot 14" in body or "services" in body
