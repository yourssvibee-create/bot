"""Shared fixtures for budget-gate smoke tests.

Every test runs with:
- DATABASE_URL absent / real DB not touched (we monkeypatch pool_db).
- pool_state counters reset between tests.
- failover state (circuit breaker + soft-cap overrides) reset.
- BOT_ID=shared so config.get() doesn't trip the per-bot isolation guard.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

# Ensure the repo root is on sys.path.
REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

# Env setup BEFORE we import shared.*
os.environ.setdefault("BOT_ID", "shared")
os.environ.setdefault("DATABASE_URL", "postgresql://fake:fake@localhost/fake")
os.environ.setdefault("GROQ_API_KEY", "TODO_pending")
# Per-bot caps for the test bot.
os.environ.setdefault("BOT_TEST_LLM_SOFT_CAP", "100")
os.environ.setdefault("BOT_TEST_LLM_HARD_CAP", "1000")
os.environ.setdefault("BOT_TEST_LLM_OVERRIDE_RATE_LIMIT", "100")
os.environ.setdefault("BOT_TEST_LLM_SOFT_CAP_TOKENS", "10000")
os.environ.setdefault("BOT_TEST_LLM_HARD_CAP_TOKENS", "100000")


@pytest.fixture(autouse=True)
def _reset_state():
    from shared.llm import pool_state, failover
    pool_state.reset_daily_counters()
    failover.reset_all()
    yield
    pool_state.reset_daily_counters()
    failover.reset_all()


@pytest.fixture
def stub_pool_db(monkeypatch):
    """Replace pool_db DB-touching helpers with in-memory stubs."""
    from shared.llm import pool_db

    state = {
        "usage_rows": [],
        "override_rows": [],
        "grants": [],
        "run_state": {},        # bot_id -> row
        "rolling": {},          # bot_id -> row
        "history": {},          # bot_id -> stats dict
        "streaks": {},          # (bot_id, task) -> int
        "approvals_task": {},   # (bot_id, task) -> int
        "output_signal": {},    # bot_id -> dict
        "db_alive": True,
        "next_usage_id": 1,
        "next_override_id": 1,
        "next_grant_id": 1,
    }

    def is_alive():
        return state["db_alive"]

    def log_usage(**kw):
        uid = state["next_usage_id"]
        state["next_usage_id"] += 1
        state["usage_rows"].append({"id": uid, **kw})
        return uid

    def log_override(**kw):
        oid = state["next_override_id"]
        state["next_override_id"] += 1
        state["override_rows"].append({"id": oid, **kw})
        return oid

    def write_grant(**kw):
        gid = state["next_grant_id"]
        state["next_grant_id"] += 1
        state["grants"].append({"id": gid, **kw})
        return gid

    def read_active_grant(bot_id, task):
        for g in reversed(state["grants"]):
            if g["bot_id"] == bot_id and g["task"] == task:
                return g
        return None

    def consume_grant(gid, **_):
        return

    def read_run_state(bot_id):
        return state["run_state"].get(bot_id)

    def write_run_state(bot_id, run_id, task, *, expected_calls=None, expected_tokens=None):
        state["run_state"][bot_id] = {
            "bot_id": bot_id, "run_id": run_id, "task": task,
            "expected_calls": expected_calls, "expected_tokens": expected_tokens,
            "used_tokens": 0, "used_calls": 0, "hb_age_sec": 0,
        }

    def heartbeat(bot_id, run_id):
        row = state["run_state"].get(bot_id)
        if row and row["run_id"] == run_id:
            row["hb_age_sec"] = 0

    def clear_run(bot_id, run_id):
        state["run_state"].pop(bot_id, None)

    def inc_run_usage(bot_id, *, tokens, calls):
        row = state["run_state"].get(bot_id)
        if row:
            row["used_tokens"] += tokens
            row["used_calls"] += calls

    def read_rolling(bot_id):
        return state["rolling"].get(bot_id)

    def read_history(bot_id):
        return state["history"].get(bot_id, {
            "total": 0, "approved": 0, "approval_rate": None,
            "median_tokens": None, "median_calls": None,
        })

    def read_streak(bot_id, task, window_days=7):
        return state["streaks"].get((bot_id, task), 0)

    def read_approvals_task(bot_id, task):
        return state["approvals_task"].get((bot_id, task), 0)

    def read_signal(bot_id, n=20):
        return state["output_signal"].get(bot_id, {
            "used_rate": None, "sample": 0,
            "avg_quality": None, "quality_sample": 0,
        })

    monkeypatch.setattr(pool_db, "is_db_alive", is_alive)
    monkeypatch.setattr(pool_db, "log_usage", log_usage)
    monkeypatch.setattr(pool_db, "log_override_decision", log_override)
    monkeypatch.setattr(pool_db, "write_grant", write_grant)
    monkeypatch.setattr(pool_db, "read_active_grant", read_active_grant)
    monkeypatch.setattr(pool_db, "consume_grant", consume_grant)
    monkeypatch.setattr(pool_db, "read_run_state", read_run_state)
    monkeypatch.setattr(pool_db, "write_run_state", write_run_state)
    monkeypatch.setattr(pool_db, "heartbeat_run_state", heartbeat)
    monkeypatch.setattr(pool_db, "clear_run_state", clear_run)
    monkeypatch.setattr(pool_db, "increment_run_state_usage", inc_run_usage)
    monkeypatch.setattr(pool_db, "read_bot_budget_rolling", read_rolling)
    monkeypatch.setattr(pool_db, "read_bot_history_7d", read_history)
    monkeypatch.setattr(pool_db, "count_consecutive_approvals_same_task", read_streak)
    monkeypatch.setattr(pool_db, "count_approvals_same_task_7d", read_approvals_task)
    monkeypatch.setattr(pool_db, "read_output_signal", read_signal)

    return state


@pytest.fixture
def stub_serve(monkeypatch):
    """Replace the LLM router call so no provider is actually hit."""
    from shared.llm import pool as pool_mod

    calls = []

    async def fake_serve(bot_id, task, prompt, preferred, temperature, max_tokens):
        calls.append({"bot_id": bot_id, "task": task,
                      "prompt_len": len(prompt), "max_tokens": max_tokens})
        text = f"[stub-{bot_id}-{task}]"
        from shared.llm import pool_state
        pool_state.increment_calls(bot_id)
        est = (len(prompt) + len(text)) // 4 + 1
        pool_state.increment_tokens(bot_id, est)
        return text, "stub", 7, est

    monkeypatch.setattr(pool_mod, "_serve", fake_serve)
    return calls


@pytest.fixture
def stub_telegram(monkeypatch):
    """Capture Telegram alerts instead of firing them."""
    from shared.llm import failover
    sent = []

    def fake_alert(reason, *, bot_id=None, extra=None):
        sent.append({"reason": reason, "bot_id": bot_id, "extra": extra})

    monkeypatch.setattr(failover, "alert", fake_alert)
    return sent
