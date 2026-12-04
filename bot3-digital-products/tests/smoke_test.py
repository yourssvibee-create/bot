"""Bot 3 end-to-end smoke test (10 checks, Bot 14 pattern).

    poetry run pytest tests/smoke_test.py -v
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
_BOT_ROOT = _HERE.parent
sys.path.insert(0, str(_BOT_ROOT))

from src import config  # noqa: E402 — fires require_bot_id({'bot3'})
from shared.config import is_placeholder  # noqa: E402


# 1. env loaded
def test_env_loaded():
    assert os.environ.get("BOT_ID") == "bot3"
    for key in ("DATABASE_URL", "TELEGRAM_BOT_TOKEN"):
        if not os.environ.get(key):
            pytest.skip(f"{key} not set — ok pre-launch")


# 2. kill switch default safe
def test_kill_switch_default_safe():
    assert config.listing_live_enabled() is False


# 3. require_bot_id guard refuses other bot ids
def test_require_bot_id_guard():
    from shared.config import require_bot_id, EnvIsolationError

    saved = os.environ.get("BOT_ID")
    os.environ["BOT_ID"] = "bot11"
    try:
        with pytest.raises(EnvIsolationError):
            require_bot_id({"bot3"})
    finally:
        if saved is not None:
            os.environ["BOT_ID"] = saved


# 4. supabase schema present
def test_supabase_schema():
    if is_placeholder(os.environ.get("DATABASE_URL")):
        pytest.skip("DATABASE_URL not set")
    from shared.db import fetch_one

    row = fetch_one(
        "SELECT to_regclass('bot3_opportunities') AS a, to_regclass('bot3_products') AS b, "
        "to_regclass('bot3_listings') AS c, to_regclass('bot3_sales') AS d, "
        "to_regclass('bot3_f5bot_alerts') AS e, to_regclass('bot3_rejected') AS f"
    )
    assert all([row["a"], row["b"], row["c"], row["d"], row["e"], row["f"]]), (
        "run: poetry run python scripts/apply_migration.py"
    )


# 5. scorer produces total
def test_scorer_total():
    from src.scoring import score_opportunity
    from src.discovery.scrape import Opportunity

    opp = Opportunity(
        source="gumroad", external_id="x1", title="Notion Finance Tracker Template",
        category="software", raw={}, observed_price=19.0, observed_sales=350,
    )
    s = score_opportunity(opp)
    assert s is not None
    assert 0 < s.total <= 100


# 6. research deep-dive returns insights (fallback path ok)
def test_research_fallback():
    from src.research import extract_niche_insights

    ins = extract_niche_insights("notion template")
    assert ins.niche == "notion template"
    assert isinstance(ins.gaps, list)


# 7. content generator produces chapters + action steps
def test_content_generator():
    from src.content import generate_content
    from src.research import NicheInsights

    ins = NicheInsights(
        niche="prompt packs", common_features=["readme"], common_pains=["shallow"],
        gaps=["agent-specific", "role-playbooks", "versioning"], competitor_titles=["A", "B"],
    )
    c = generate_content("Prompt Pack: Executive Agent Playbook", ins)
    assert len(c.chapters) >= 4
    assert all(ch.action_steps for ch in c.chapters[:-1])


# 8. pricing computes 3 tiers in band
def test_pricing_tiers():
    from src.pricing import compute_tiers

    t = compute_tiers([12.0, 19.0, 29.0, 27.0, 35.0], niche="notion template")
    assert t.basic["price"] <= t.standard["price"] <= t.premium["price"] * 1.001


# 9. assembly PDF renders (html fallback ok without wkhtmltopdf)
def test_assembly_pdf(tmp_path: Path):
    from src.assembly import assemble_pdf
    from src.content import generate_content
    from src.research import NicheInsights

    ins = NicheInsights(niche="x", common_features=[], common_pains=[], gaps=["a", "b"], competitor_titles=[])
    c = generate_content("Test Guide", ins)
    out = tmp_path / "x.pdf"
    assemble_pdf(c, out)
    assert out.exists() or (tmp_path / "x.html").exists()


# 10. approval handler registered b3:* callbacks
def test_approval_registered():
    from src import approval_handler  # noqa: F401
    from shared.approval_poll_core import _CALLBACK_HANDLERS

    prefixes = {p for p, _ in _CALLBACK_HANDLERS}
    assert {"b3:oa:", "b3:or:", "b3:pa:", "b3:pr:", "b3:fa:", "b3:fr:"}.issubset(prefixes)


# 11. orchestrator + publishers importable
def test_core_modules_importable():
    from src import orchestrator  # noqa: F401
    from src.publish import gumroad, whop, lemonsqueezy  # noqa: F401
    from src.f5bot import ingest_once  # noqa: F401
    from src.sales import poll_all  # noqa: F401


# 12. workers/approval_poll.py knows about bot3
def test_workers_wired():
    worker = _BOT_ROOT.parent / "workers" / "approval_poll.py"
    text = worker.read_text(encoding="utf-8")
    assert '"bot3-digital-products"' in text and '"bot3"' in text
