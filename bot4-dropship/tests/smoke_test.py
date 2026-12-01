"""Bot 4 end-to-end smoke test (10 checks, Bot 14 pattern).

    poetry run pytest tests/smoke_test.py -v

Each test skips when the corresponding credential is absent, so the
suite greens progressively as secrets are provisioned.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
_BOT_ROOT = _HERE.parent
sys.path.insert(0, str(_BOT_ROOT))

from src import config  # noqa: E402 — fires require_bot_id({'bot4'})
from shared.config import is_placeholder  # noqa: E402


# 1. env loaded
def test_env_loaded():
    assert os.environ.get("BOT_ID") == "bot4"
    for key in ("DATABASE_URL", "TELEGRAM_BOT_TOKEN"):
        if not os.environ.get(key):
            pytest.skip(f"{key} not set — ok pre-launch")


# 2. kill switches default safe
def test_kill_switches_default_safe():
    assert config.listing_live_enabled() is False
    assert config.auto_dispatch_enabled() is False


# 3. require_bot_id guard refuses other bot ids
def test_require_bot_id_guard():
    from shared.config import require_bot_id, EnvIsolationError

    saved = os.environ.get("BOT_ID")
    os.environ["BOT_ID"] = "bot14"
    try:
        with pytest.raises(EnvIsolationError):
            require_bot_id({"bot4"})
    finally:
        if saved is not None:
            os.environ["BOT_ID"] = saved


# 4. supabase schema present
def test_supabase_schema():
    if is_placeholder(os.environ.get("DATABASE_URL")):
        pytest.skip("DATABASE_URL not set")
    from shared.db import fetch_one

    row = fetch_one(
        "SELECT to_regclass('bot4_opportunities') AS a, to_regclass('bot4_products') AS b, "
        "to_regclass('bot4_orders') AS c, to_regclass('bot4_suppliers') AS d, "
        "to_regclass('bot4_landing_pages') AS e, to_regclass('bot4_refunds') AS f, "
        "to_regclass('bot4_rejected') AS g"
    )
    assert all([row["a"], row["b"], row["c"], row["d"], row["e"], row["f"], row["g"]]), (
        "run: poetry run python scripts/apply_migration.py"
    )


# 5. legal classifier blocks trademark
def test_legal_classifier_trademarks():
    from src.scoring import legal_risk

    r = legal_risk("Disney princess bedtime set with Mickey Mouse", "")
    assert r.blocked and "trademark" in r.reasons


# 6. legal classifier blocks medical claims
def test_legal_classifier_medical():
    from src.scoring import legal_risk

    r = legal_risk("Natural supplement that cures diabetes in 30 days", "")
    assert r.blocked and "medical_claim" in r.reasons


# 7. scorer produces 100-point total
def test_scorer_total():
    from src.scoring import score_opportunity
    from src.discovery.scrape import Opportunity

    opp = Opportunity(
        source="tiktok_cc", external_id="x1",
        title="LED aromatherapy diffuser", raw={}, market="US",
        ad_running_days=30, supplier_cost=8.0, retail_price=29.99,
    )
    s = score_opportunity(opp, min_margin_ratio=3.0, has_cj_match=True)
    assert s is not None
    assert 0 < s.total <= 100


# 8. copy generator produces 5 bullets + FAQ
def test_copy_generator():
    from src.copy import generate_copy

    c = generate_copy("insulated coffee tumbler", market="UK")
    assert len(c.bullets) == 5 and len(c.faq) == 5 and c.title


# 9. landing page renders HTML
def test_landing_html_dry():
    from src.landing import deploy_landing

    r = deploy_landing(
        slug="smoke", title="X", description="Y", bullets=["a", "b"],
        faq=[{"q": "?", "a": "!"}], main_image="x.png", price=29.99,
        shopify_url="https://shop.ominvo.com/products/x", seo_title="X", seo_description="Y",
    )
    # Dry mode writes a local file
    assert r.slug == "smoke"


# 10. approval handler registered b4:* callbacks
def test_approval_registered():
    from src import approval_handler  # noqa: F401
    from shared.approval_poll_core import _CALLBACK_HANDLERS

    prefixes = {p for p, _ in _CALLBACK_HANDLERS}
    assert {"b4:pa:", "b4:pr:", "b4:oa:", "b4:or:"}.issubset(prefixes)


# 11. orchestrator + supplier chain importable
def test_core_modules_importable():
    from src import orchestrator  # noqa: F401
    from src.suppliers import match_supplier  # noqa: F401
    from src.orders.webhook import handle_shopify_order  # noqa: F401
    from src.orders.dispatch import dispatch_order  # noqa: F401
    from src.refunds import ingest_stripe_dispute  # noqa: F401


# 12. workers/approval_poll.py knows about bot4
def test_workers_wired():
    worker = _BOT_ROOT.parent / "workers" / "approval_poll.py"
    text = worker.read_text(encoding="utf-8")
    assert '"bot4-dropship"' in text and '"bot4"' in text
