-- Bot 6 — brand voice layer migration.
--
-- Adds:
--   1. bot6_priority_queue      (rapid-response <90-min publish gate)
--   2. bot6_crosspost_log       (>10k winners cross-posted to Bot 2 / @omin_vo)
--   3. bot2_drafts              (inbox Bot 2's content-generator polls — created
--                                if missing; Bot 2 may later alter it)
--
-- Also normalizes brand names to the code-side literal: `viralclips`
-- (no underscore). Schema 001 used `viral_clips`; src/virality_gate.py
-- already uses `viralclips`. This migration is the point we reconcile.
--
-- Idempotent — re-runnable.

-- ─── 0. Brand name normalization ─────────────────────────────────────────
UPDATE bot6_sources    SET brand = 'viralclips' WHERE brand = 'viral_clips';
UPDATE bot6_candidates SET brand = 'viralclips' WHERE brand = 'viral_clips';
UPDATE bot6_clips      SET brand = 'viralclips' WHERE brand = 'viral_clips';
UPDATE bot6_accounts   SET brand = 'viralclips' WHERE brand = 'viral_clips';

-- Loosen then re-tighten the CHECK on bot6_sources. Other tables have
-- brand as free TEXT NOT NULL — leave them, the app layer enforces the
-- Literal via Brand type.
DO $$
BEGIN
  IF EXISTS (
    SELECT 1 FROM information_schema.check_constraints
     WHERE constraint_name LIKE 'bot6_sources_brand_check%'
  ) THEN
    ALTER TABLE bot6_sources DROP CONSTRAINT IF EXISTS bot6_sources_brand_check;
  END IF;
END$$;

ALTER TABLE bot6_sources
  ADD CONSTRAINT bot6_sources_brand_check
  CHECK (brand IN ('viralclips','gta6vault','controversies'));

-- ─── 1. bot6_priority_queue ──────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS bot6_priority_queue (
  candidate_id          UUID PRIMARY KEY REFERENCES bot6_candidates(id) ON DELETE CASCADE,
  brand                 TEXT NOT NULL CHECK (brand IN ('viralclips','gta6vault','controversies')),
  priority              SMALLINT NOT NULL,                      -- 0=MAX, 1=HIGH, 2=MEDIUM, 3=LOW
  deadline_utc          TIMESTAMPTZ NOT NULL,
  source_published_utc  TIMESTAMPTZ NOT NULL,
  status                TEXT NOT NULL DEFAULT 'queued'
                        CHECK (status IN ('queued','publishing','published','dead')),
  created_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at            TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_bot6_pq_ready
  ON bot6_priority_queue (priority ASC, deadline_utc ASC)
  WHERE status = 'queued';

CREATE INDEX IF NOT EXISTS idx_bot6_pq_expiry
  ON bot6_priority_queue (deadline_utc)
  WHERE status = 'queued';

-- ─── 2. bot6_crosspost_log ───────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS bot6_crosspost_log (
  id             BIGSERIAL PRIMARY KEY,
  candidate_id   UUID NOT NULL REFERENCES bot6_candidates(id) ON DELETE CASCADE,
  brand          TEXT NOT NULL,
  bot2_draft_id  TEXT,
  posted_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (candidate_id)        -- one cross-post per Bot 6 clip, ever
);

CREATE INDEX IF NOT EXISTS idx_bot6_crosspost_brand_time
  ON bot6_crosspost_log (brand, posted_at DESC);

-- ─── 3. bot2_drafts (shared inbox) ───────────────────────────────────────
-- Owned by Bot 2 long-term; created here if missing so Bot 6's cross-post
-- bridge can enqueue even before Bot 2 ships its own migration for it.
CREATE TABLE IF NOT EXISTS bot2_drafts (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source_bot  TEXT NOT NULL,                          -- 'bot6', later others
  source_ref  TEXT NOT NULL,                          -- e.g. bot6 candidate_id
  caption     TEXT NOT NULL,
  link_url    TEXT,
  status      TEXT NOT NULL DEFAULT 'draft'
              CHECK (status IN ('draft','approved','published','rejected')),
  created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_bot2_drafts_status
  ON bot2_drafts (status, created_at DESC);
