-- 006_budget_gate.sql — 8-worker budget gate: dual meter, measured grants,
-- ephemeral run state, rolling stats view.
--
-- Builds on 004_llm_pool.sql. Additive: we ALTER the two existing tables
-- and ADD three new ones. Safe to re-run.

-- ---------------------------------------------------------------------------
-- 1. Extend llm_override_decisions with workers 5-8 + measured-grant fields.
-- ---------------------------------------------------------------------------
ALTER TABLE llm_override_decisions
  ADD COLUMN IF NOT EXISTS worker5_verdict TEXT,
  ADD COLUMN IF NOT EXISTS worker5_reason  TEXT,
  ADD COLUMN IF NOT EXISTS worker6_verdict TEXT,
  ADD COLUMN IF NOT EXISTS worker6_reason  TEXT,
  ADD COLUMN IF NOT EXISTS worker7_verdict TEXT,
  ADD COLUMN IF NOT EXISTS worker7_reason  TEXT,
  ADD COLUMN IF NOT EXISTS worker8_verdict TEXT,
  ADD COLUMN IF NOT EXISTS worker8_reason  TEXT,
  ADD COLUMN IF NOT EXISTS debate_votes_approve  INT,
  ADD COLUMN IF NOT EXISTS requested_tokens      INT,
  ADD COLUMN IF NOT EXISTS requested_calls       INT,
  ADD COLUMN IF NOT EXISTS measured_grant_tokens INT,
  ADD COLUMN IF NOT EXISTS measured_grant_calls  INT,
  ADD COLUMN IF NOT EXISTS auto_approve_streak   BOOL NOT NULL DEFAULT false;

-- ---------------------------------------------------------------------------
-- 2. Extend llm_usage with output-consumption + quality signal.
-- ---------------------------------------------------------------------------
ALTER TABLE llm_usage
  ADD COLUMN IF NOT EXISTS output_consumed      BOOL NOT NULL DEFAULT false,
  ADD COLUMN IF NOT EXISTS output_consumed_at   TIMESTAMPTZ,
  ADD COLUMN IF NOT EXISTS output_quality_score REAL;

CREATE INDEX IF NOT EXISTS llm_usage_consumed
  ON llm_usage (bot_id, output_consumed, ts DESC);

-- ---------------------------------------------------------------------------
-- 3. Ephemeral per-bot run state (one row per in-flight job).
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS bot_run_state (
  bot_id          TEXT PRIMARY KEY,
  run_id          TEXT NOT NULL,
  started_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
  task            TEXT,
  expected_calls  INT,
  expected_tokens INT,
  used_tokens     INT NOT NULL DEFAULT 0,
  used_calls      INT NOT NULL DEFAULT 0,
  heartbeat_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS bot_run_state_hb ON bot_run_state (heartbeat_at);

-- ---------------------------------------------------------------------------
-- 4. Budget grants (one row per approved override, 24h TTL).
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS bot_budget_grants (
  id             BIGSERIAL PRIMARY KEY,
  ts             TIMESTAMPTZ NOT NULL DEFAULT now(),
  bot_id         TEXT NOT NULL,
  task           TEXT NOT NULL,
  grant_tokens   INT NOT NULL,
  grant_calls    INT NOT NULL,
  consumed_tokens INT NOT NULL DEFAULT 0,
  consumed_calls  INT NOT NULL DEFAULT 0,
  expires_at     TIMESTAMPTZ NOT NULL,
  debate_id      BIGINT REFERENCES llm_override_decisions(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS bot_budget_grants_live
  ON bot_budget_grants (bot_id, expires_at DESC);

-- ---------------------------------------------------------------------------
-- 5. Rolling stats materialized view (refresh every 5 min via GHA cron).
-- ---------------------------------------------------------------------------
CREATE MATERIALIZED VIEW IF NOT EXISTS bot_budget_rolling AS
WITH per_bot AS (
  SELECT
    bot_id,
    COUNT(*) FILTER (WHERE ts > now() - interval '1 hour')  AS requests_1h,
    COUNT(*) FILTER (WHERE ts > now() - interval '24 hours') AS requests_24h,
    COUNT(*) FILTER (WHERE ts > now() - interval '7 days')   AS requests_7d,
    COUNT(*) FILTER (WHERE final = 'APPROVED' AND ts > now() - interval '24 hours') AS approvals_24h,
    COUNT(*) FILTER (WHERE final = 'APPROVED' AND ts > now() - interval '7 days')   AS approvals_7d,
    COUNT(*) FILTER (WHERE final IN ('WORKER_REJECTED','HARD_CAP_REJECTED')
                     AND ts > now() - interval '7 days')     AS denials_7d,
    MAX(ts) FILTER (WHERE final IN ('WORKER_REJECTED','HARD_CAP_REJECTED')) AS last_denial_ts
  FROM llm_override_decisions
  GROUP BY bot_id
)
SELECT
  bot_id,
  requests_1h, requests_24h, requests_7d,
  approvals_24h, approvals_7d, denials_7d,
  CASE WHEN requests_7d > 0
       THEN approvals_7d::float / requests_7d::float
       ELSE 0.0 END AS approval_rate_7d,
  last_denial_ts,
  now() AS refreshed_at
FROM per_bot;

CREATE UNIQUE INDEX IF NOT EXISTS bot_budget_rolling_pk
  ON bot_budget_rolling (bot_id);

-- NOTE: partitioning llm_usage by month (per spec) is out of scope for a
-- live ALTER — it requires a fresh partitioned table + data move. Leaving
-- a documentation stub here; see scripts/budget_gate_partition_llm_usage.sql
-- (future) for the one-off migration.
