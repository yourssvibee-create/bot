-- Shared primitives for cross-bot outreach (Bot 1 / Bot 2 / Bot 8 / Bot 9).
--
-- 1. shared_outreach_optouts  — one block applies to all four bots.
-- 2. shared_dm_sends          — rolling ledger for the 15/account/day cap.
--
-- Idempotent (CREATE ... IF NOT EXISTS). Safe to re-run.

CREATE TABLE IF NOT EXISTS shared_outreach_optouts (
  id            BIGSERIAL PRIMARY KEY,
  platform      TEXT NOT NULL,       -- x | linkedin | instagram | tiktok | youtube | email
  handle        TEXT NOT NULL,       -- normalized: no leading @, email lowercased
  origin_bot    TEXT NOT NULL,       -- 'bot1' | 'bot8' | 'bot9'  (diagnostics only)
  reason        TEXT,
  prospect_ref  TEXT,                -- caller-side prospect UUID, free-form
  added_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (platform, handle)
);

CREATE INDEX IF NOT EXISTS idx_shared_optouts_handle
  ON shared_outreach_optouts (platform, handle);


CREATE TABLE IF NOT EXISTS shared_dm_sends (
  id            BIGSERIAL PRIMARY KEY,
  platform      TEXT NOT NULL,
  account_tag   TEXT NOT NULL,       -- Bot 2 account label, e.g. 'x_ominvo_main'
  origin_bot    TEXT NOT NULL,       -- 'bot1' | 'bot2' | 'bot8' | 'bot9'
  prospect_ref  TEXT,
  sent_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_shared_dm_sends_window
  ON shared_dm_sends (platform, account_tag, sent_at DESC);
