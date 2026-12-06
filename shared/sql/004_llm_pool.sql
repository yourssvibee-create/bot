-- Day-16 shared LLM pool: usage + override telemetry.
-- Written by pool_db.log_usage() and pool_db.log_override_decision().

CREATE TABLE IF NOT EXISTS llm_usage (
  id            BIGSERIAL PRIMARY KEY,
  ts            TIMESTAMPTZ NOT NULL DEFAULT now(),
  bot_id        TEXT NOT NULL,
  task          TEXT NOT NULL,
  provider      TEXT NOT NULL,
  key_idx       INT  NOT NULL,
  prompt_hash   TEXT,
  latency_ms    INT,
  input_tokens  INT,
  output_tokens INT,
  success       BOOL NOT NULL,
  error         TEXT
);
CREATE INDEX IF NOT EXISTS llm_usage_bot_ts ON llm_usage (bot_id, ts DESC);
CREATE INDEX IF NOT EXISTS llm_usage_prov_ts ON llm_usage (provider, ts DESC);

CREATE TABLE IF NOT EXISTS llm_override_decisions (
  id               BIGSERIAL PRIMARY KEY,
  ts               TIMESTAMPTZ NOT NULL DEFAULT now(),
  bot_id           TEXT NOT NULL,
  task             TEXT NOT NULL,
  prompt_hash      TEXT,
  retry_reason     TEXT,
  worker1_verdict  TEXT, worker1_reason TEXT,
  worker2_verdict  TEXT, worker2_reason TEXT,
  worker3_verdict  TEXT, worker3_reason TEXT,
  worker4_verdict  TEXT, worker4_reason TEXT, worker4_utility INT,
  final            TEXT NOT NULL,
  served           BOOL NOT NULL DEFAULT false
);
CREATE INDEX IF NOT EXISTS llm_override_bot_ts ON llm_override_decisions (bot_id, ts DESC);
CREATE INDEX IF NOT EXISTS llm_override_final_ts ON llm_override_decisions (final, ts DESC);
