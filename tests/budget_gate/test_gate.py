"""13 smoke tests for the 8-worker budget gate.

All tests run with pool_db + the LLM router stubbed, so no real Supabase
or LLM is required.
"""
from __future__ import annotations

import pytest

from shared.llm import pool as pool_mod
from shared.llm import budget_gate, pool_state, failover
from shared.llm.pool import (
    LLMCappedError,
    LLMHardCappedError,
    LLMWasteRejectedError,
)


BOT = "bot_test"

# Capture the real run_gate BEFORE any monkeypatch so _patched_run_gate
# (which replaces budget_gate.run_gate) can still invoke the original.
_REAL_RUN_GATE = budget_gate.run_gate


def _mk_verdicts(approve: int = 8, with_estimates: tuple[int, ...] = ()) -> list[dict]:
    """Build a canned verdict list — `approve` APPROVE, rest ABSTAIN."""
    out = []
    for i in range(8):
        if i < approve:
            v = {"worker": f"w{i+1}", "verdict": "APPROVE", "reason": "ok"}
            if i < len(with_estimates):
                v["estimated_need_tokens"] = with_estimates[i]
                v["estimated_need_calls"] = 1
            out.append(v)
        else:
            out.append({"worker": f"w{i+1}", "verdict": "ABSTAIN", "reason": "dunno"})
    return out


# ---------------------------------------------------------------------------
# 1. under soft cap passes
# ---------------------------------------------------------------------------
def test_under_soft_cap_passes(stub_pool_db, stub_serve):
    r = pool_mod.call(BOT, "draft_x", "hello world",
                      requested_tokens=500, requested_calls=1)
    assert r.text.startswith("[stub-")
    assert not r.override_used
    assert len(stub_serve) == 1


# ---------------------------------------------------------------------------
# 2. over soft cap without retry denies
# ---------------------------------------------------------------------------
def test_over_soft_cap_without_retry_denies(stub_pool_db, stub_serve):
    # Burn through the call-cap of 100.
    for _ in range(100):
        pool_state.increment_calls(BOT)
    with pytest.raises(LLMCappedError):
        pool_mod.call(BOT, "draft_x", "another prompt",
                      requested_tokens=500)


# ---------------------------------------------------------------------------
# 3. retry triggers gate → writes 8-worker row
# ---------------------------------------------------------------------------
def test_retry_triggers_gate(stub_pool_db, stub_serve, monkeypatch):
    for _ in range(100):
        pool_state.increment_calls(BOT)
    verdicts = _mk_verdicts(approve=6, with_estimates=(800, 1000, 1200, 1500))
    monkeypatch.setattr(budget_gate, "run_gate",
                        lambda *a, **kw: _patched_run_gate(verdicts, *a, **kw))
    r = pool_mod.call(BOT, "draft_x", "retry prompt",
                      retry=True, retry_reason="needed more",
                      requested_tokens=2000, requested_calls=1)
    assert r.override_used is True
    # exactly one override row was logged, with 8 worker verdicts:
    rows = stub_pool_db["override_rows"]
    assert len(rows) == 1
    assert len(rows[0]["verdicts"]) == 8


def _patched_run_gate(verdicts, *args, **kw):
    """Helper: build a real GateDecision using the mocked verdict list.
    Accepts both the (bot_id, task, prompt) positional form used by pool.py
    and the keyword-only form used by tests that call run_gate directly."""
    bot = args[0] if len(args) > 0 else kw.get("bot_id", BOT)
    task = args[1] if len(args) > 1 else kw.get("task", "t")
    prompt = args[2] if len(args) > 2 else kw.get("prompt", "p")
    return _REAL_RUN_GATE(
        bot, task, prompt,
        retry_reason=kw.get("retry_reason", ""),
        requested_tokens=kw.get("requested_tokens", 0),
        requested_calls=kw.get("requested_calls", 0),
        hard_cap_tokens_remaining=kw.get("hard_cap_tokens_remaining"),
        hard_cap_calls_remaining=kw.get("hard_cap_calls_remaining"),
        verdicts_override=verdicts,
    )


# ---------------------------------------------------------------------------
# 4. simple majority approves
# ---------------------------------------------------------------------------
def test_simple_majority_approves(stub_pool_db, stub_serve, monkeypatch):
    for _ in range(100):
        pool_state.increment_calls(BOT)
    verdicts = _mk_verdicts(approve=6, with_estimates=(800, 1000, 1200))
    monkeypatch.setattr(budget_gate, "run_gate",
                        lambda *a, **kw: _patched_run_gate(verdicts, *a, **kw))
    r = pool_mod.call(BOT, "draft_x", "p", retry=True, retry_reason="r",
                      requested_tokens=2000, requested_calls=1)
    assert r.override_used
    assert len(stub_pool_db["grants"]) == 1
    assert stub_pool_db["grants"][0]["grant_tokens"] > 0


# ---------------------------------------------------------------------------
# 5. minority denies
# ---------------------------------------------------------------------------
def test_minority_denies(stub_pool_db, stub_serve, monkeypatch):
    for _ in range(100):
        pool_state.increment_calls(BOT)
    verdicts = _mk_verdicts(approve=3)
    # Pad remaining slots as DENY so we're not accidentally 3A + 5ABSTAIN.
    for i in range(3, 8):
        verdicts[i] = {"worker": f"w{i+1}", "verdict": "DENY", "reason": "no"}
    monkeypatch.setattr(budget_gate, "run_gate",
                        lambda *a, **kw: _patched_run_gate(verdicts, *a, **kw))
    with pytest.raises(LLMWasteRejectedError):
        pool_mod.call(BOT, "draft_x", "p", retry=True, retry_reason="r",
                      requested_tokens=2000, requested_calls=1)
    assert len(stub_pool_db["grants"]) == 0


# ---------------------------------------------------------------------------
# 6. measured grant = median of estimates (NOT requested)
# ---------------------------------------------------------------------------
def test_measured_grant_median(stub_pool_db):
    verdicts = _mk_verdicts(approve=6, with_estimates=(800, 1000, 1200, 1500))
    d = budget_gate.run_gate(
        BOT, "draft_x", "p",
        requested_tokens=2000, requested_calls=1,
        verdicts_override=verdicts,
    )
    assert d.approved
    # median([800, 1000, 1200, 1500]) = 1100
    assert d.grant_tokens == 1100


# ---------------------------------------------------------------------------
# 7. hard veto overrides majority
# ---------------------------------------------------------------------------
def test_hard_veto(stub_pool_db):
    verdicts = _mk_verdicts(approve=7)
    verdicts[1] = {"worker": "redundancy", "verdict": "DENY",
                   "reason": "redundant spam detected"}
    d = budget_gate.run_gate(BOT, "draft_x", "p",
                             requested_tokens=1000, requested_calls=1,
                             verdicts_override=verdicts)
    assert d.final == "HARD_VETO"
    assert not d.approved


# ---------------------------------------------------------------------------
# 8. fail-open when DB unavailable
# ---------------------------------------------------------------------------
def test_fail_open_when_db_unavailable(stub_pool_db, stub_serve, stub_telegram):
    for _ in range(100):
        pool_state.increment_calls(BOT)
    stub_pool_db["db_alive"] = False
    r = pool_mod.call(BOT, "draft_x", "p", retry=True, retry_reason="r",
                      requested_tokens=2000, requested_calls=1)
    assert r.fail_open is True
    assert r.grant_tokens == 1000   # 0.5 × 2000
    # Telegram alert fired
    assert any("fail-open" in (s["reason"] or "").lower() for s in stub_telegram)


# ---------------------------------------------------------------------------
# 9. 3+ abstain → insufficient signal
# ---------------------------------------------------------------------------
def test_abstain_cascade(stub_pool_db):
    verdicts = _mk_verdicts(approve=3)
    # 3 APPROVE + 5 ABSTAIN (already ABSTAIN by default)
    d = budget_gate.run_gate(BOT, "draft_x", "p",
                             requested_tokens=1000, requested_calls=1,
                             verdicts_override=verdicts)
    assert d.final == "INSUFFICIENT_SIGNAL"


# ---------------------------------------------------------------------------
# 10. persistent-asking auto-approves at 100%
# ---------------------------------------------------------------------------
def test_persistent_asking_auto_approve(stub_pool_db):
    verdicts = _mk_verdicts(approve=4)
    verdicts[7] = {"worker": "frequency", "verdict": "APPROVE",
                   "reason": "persistent asking", "auto_approve": True}
    d = budget_gate.run_gate(BOT, "draft_x", "p",
                             requested_tokens=2000, requested_calls=1,
                             verdicts_override=verdicts)
    assert d.approved
    assert d.auto_approve_streak
    # 100% of requested (clamped by hard cap, which is large here)
    assert d.grant_tokens == 2000


# ---------------------------------------------------------------------------
# 11. circuit breaker: 20 consecutive denies → next bypasses
# ---------------------------------------------------------------------------
def test_circuit_breaker(stub_pool_db, stub_serve, stub_telegram, monkeypatch):
    for _ in range(100):
        pool_state.increment_calls(BOT)
    # Force 20 denies by always returning minority approve.
    verdicts = _mk_verdicts(approve=2)
    for i in range(2, 8):
        verdicts[i] = {"worker": f"w{i+1}", "verdict": "DENY", "reason": "no"}
    monkeypatch.setattr(budget_gate, "run_gate",
                        lambda *a, **kw: _patched_run_gate(verdicts, *a, **kw))
    for _ in range(20):
        with pytest.raises(LLMWasteRejectedError):
            pool_mod.call(BOT, "draft_x", "p",
                          retry=True, retry_reason="r",
                          requested_tokens=1000, requested_calls=1)
    # 21st: circuit open → bypass with 0.5× grant, no gate call.
    assert failover.circuit_open(BOT)
    r = pool_mod.call(BOT, "draft_x", "p",
                      retry=True, retry_reason="r",
                      requested_tokens=1000, requested_calls=1)
    assert r.fail_open is True
    assert r.grant_tokens == 500


# ---------------------------------------------------------------------------
# 12. no bot_run_state → worker 6 abstains, doesn't block
# ---------------------------------------------------------------------------
def test_run_state_absent_worker6_abstains(stub_pool_db):
    from shared.llm.workers import work as work_mod  # module, not the alias
    import importlib
    work_mod = importlib.import_module("shared.llm.workers.work")
    v = work_mod.check(BOT, "draft_x", "p")
    assert v["verdict"] == "DENY"
    # Per spec: no active run → DENY (budget asked without a job is suspicious).
    # If the table is UNAVAILABLE (exception), it ABSTAINS instead:
    from shared.llm import pool_db as pdb
    import pytest as _pt

    def broken(*a, **kw):
        raise RuntimeError("table missing")

    with _pt.MonkeyPatch.context() as mp:
        mp.setattr(pdb, "read_run_state", broken)
        v2 = work_mod.check(BOT, "draft_x", "p")
        assert v2["verdict"] == "ABSTAIN"


# ---------------------------------------------------------------------------
# 13. low used_rate → output_utility denies (via worker 4 or 7)
# ---------------------------------------------------------------------------
def test_output_utility_denies_on_low_used_rate(stub_pool_db):
    # Seed the output signal with used_rate well below 0.3 and bad quality
    # so the gate's output worker (w7) denies deterministically.
    stub_pool_db["output_signal"][BOT] = {
        "used_rate": 0.05, "sample": 20,
        "avg_quality": 20.0, "quality_sample": 50,
    }
    import importlib
    output_mod = importlib.import_module("shared.llm.workers.output")
    v = output_mod.check(BOT, "draft_x", "p", retry_reason="r")
    assert v["verdict"] == "DENY"
    assert "quality" in v["reason"]
