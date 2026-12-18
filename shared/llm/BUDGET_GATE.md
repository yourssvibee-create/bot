# 8-worker LLM budget gate

**Scope:** every bot that routes through `shared.llm.router` /
`shared.llm.pool.call()`. Bots still reading `GROQ_API_KEY` directly (per
`claude/api-consolidation-audit.md` §4: bot3, bot4, bot5, bot11, bot14,
bot15, bot16) **bypass this gate** until they are migrated.

## How a call flows

1. `call(bot_id, task, prompt, requested_tokens=..., requested_calls=...)`.
2. Dual-meter soft cap: either `today_calls >= BOT_N_LLM_SOFT_CAP` **or**
   `today_tokens >= BOT_N_LLM_SOFT_CAP_TOKENS` → the under-cap path is
   skipped and a non-retry call raises `LLMCappedError`.
3. On `retry=True`, 8 workers run in parallel:
   | # | Name            | Vocabulary                          |
   |---|-----------------|-------------------------------------|
   | 1 | spec_fit        | legacy PASS/FAIL → APPROVE/DENY     |
   | 2 | redundancy      | legacy PASS/FAIL (near-duplicate)   |
   | 3 | pool_health     | legacy PASS/FAIL (fleet ceiling)    |
   | 4 | output_utility  | legacy PASS/FAIL (cheap LLM utility)|
   | 5 | history         | APPROVE/DENY/ABSTAIN (7d approval % + median grant) |
   | 6 | work            | APPROVE/DENY/ABSTAIN (active run_state) |
   | 7 | output          | APPROVE/DENY/ABSTAIN (50-row quality) |
   | 8 | frequency       | APPROVE/DENY/ABSTAIN (rolling MV + streak) |
4. Aggregator in `budget_gate.run_gate`:
   - any DENY with `hard_veto=True` or reason containing `spam`/`runaway`
     → `HARD_VETO` (final decision overridden regardless of counts)
   - `approve >= 6` → `APPROVED`
   - `4 <= approve <= 5` → `APPROVED` with measured reduction
   - `abstain >= 3` and `approve < 4` → `INSUFFICIENT_SIGNAL`
   - else → `WORKER_REJECTED`
5. Measured grant tokens = `median(worker.estimated_need_tokens)`, falling
   back to `requested * 0.75`, clamped to `[0, min(requested, hard_cap_remaining)]`.
   Same for calls. `auto_approve_streak` (worker 8) overrides to 100%.
6. Decision persisted to `llm_override_decisions`; approved grants written
   to `bot_budget_grants` (24h TTL).

## Fail-open

- `shared.llm.pool_db.is_db_alive()` returns False → router grants at
  `requested * 0.5`, appends to `/tmp/override_decisions_local.jsonl`,
  fires a throttled Telegram alert (30-min cooldown per bot).
- `bot_run_state` unavailable → worker 6 ABSTAINs.
- `bot_budget_rolling` MV stale (> 30 min) → worker 8 ABSTAINs + log.
- Worker 7's cheap LLM call fails → ABSTAIN.
- Any worker raising an uncaught exception → that worker ABSTAINs, others
  continue (see `budget_gate._safe_run`).

## Circuit breaker

Per-bot sliding counter of consecutive denies. 20 in a row → circuit opens
for 1h. While open, retries bypass the gate at `requested * 0.5` and a
Telegram alert fires. See `shared/llm/failover.py`.

## Persistent-asking escalation

Worker 8 flags `auto_approve=True` when the bot has ≥3 consecutive APPROVED
grants for the same task in 7 days → gate approves at 100% of requested.

Separately, `pool.acall` checks 7d-approvals for the same task; at ≥10 it
calls `failover.raise_soft_cap_20pct(bot_id, current_cap)` which bumps the
in-process soft cap by 20% and alerts.

## Bot integration (not yet wired into any bot's `main()`)

```python
from shared.llm.pool_db import (
    write_run_state, heartbeat_run_state, clear_run_state,
    mark_output_consumed,
)

# at job start
write_run_state(bot_id, run_id, task="daily_draft",
                expected_calls=50, expected_tokens=120_000)

# every 5 min
heartbeat_run_state(bot_id, run_id)

# when a downstream processor consumes an LLM output
mark_output_consumed(llm_usage_id, quality_score=85.0)

# at job end
clear_run_state(bot_id, run_id)
```

Pass `requested_tokens=` and `requested_calls=` to `call()` on the retry
path so the gate can size a measured grant instead of defaulting to
`requested * 0.75`.

## Schema

`shared/sql/006_budget_gate.sql` is additive and safe to re-run:
- extends `llm_override_decisions` (8 worker cols + requested/measured + flags)
- extends `llm_usage` (output_consumed, output_quality_score)
- adds `bot_run_state`, `bot_budget_grants`
- adds `bot_budget_rolling` materialized view (refreshed every 5 min by
  `.github/workflows/budget-gate-refresh.yml`)

`.github/workflows/bot-run-state-cleanup.yml` sweeps run_state rows
whose heartbeat is older than 2h, hourly.

## Tests

`tests/budget_gate/test_gate.py` — 13 smoke tests, all green as of
2026-12-18. Run with `python -m pytest tests/budget_gate/ -xvs`.
