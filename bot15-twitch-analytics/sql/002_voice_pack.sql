-- Bot 19 — Voice pack additions
-- Migration 002: touches, trials, subs, case studies, review, spend

BEGIN;

CREATE TABLE IF NOT EXISTS bot15_pitch_touches (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  streamer_id   UUID NOT NULL,
  touch_no      INT  NOT NULL CHECK (touch_no IN (1,2,3)),
  channel       TEXT NOT NULL CHECK (channel IN ('email','twitch_whisper')),
  sent_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  body_sha      TEXT,
  observation_used TEXT,
  UNIQUE (streamer_id, touch_no)
);

CREATE TABLE IF NOT EXISTS bot15_reports (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  streamer_id   UUID NOT NULL,
  pdf_path      TEXT,
  findings      JSONB NOT NULL,
  generated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  opened_at     TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS ix_bot15_reports_streamer ON bot15_reports (streamer_id, generated_at DESC);

CREATE TABLE IF NOT EXISTS bot15_trials (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  streamer_id   UUID NOT NULL,
  started_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  converted_at  TIMESTAMPTZ,
  cancelled_at  TIMESTAMPTZ,
  stripe_sub_id TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS bot15_subs (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  streamer_id   UUID NOT NULL,
  stripe_sub_id TEXT UNIQUE,
  status        TEXT NOT NULL DEFAULT 'active'
                  CHECK (status IN ('active','past_due','canceled','paused')),
  started_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  canceled_at   TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS bot15_case_studies (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  streamer_id   UUID NOT NULL,
  landing_slug  TEXT UNIQUE NOT NULL,
  consent_at    TIMESTAMPTZ,
  published_at  TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS bot15_review_queue (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  kind          TEXT NOT NULL,
  payload       JSONB NOT NULL,
  reason        TEXT,
  status        TEXT NOT NULL DEFAULT 'pending'
                  CHECK (status IN ('pending','approved','rejected','expired')),
  created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  decided_at    TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS bot15_spend_log (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  op_kind       TEXT NOT NULL,
  cents         INT  NOT NULL,
  ref_id        UUID,
  spent_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_bot15_spend_day ON bot15_spend_log (spent_at);

CREATE TABLE IF NOT EXISTS bot15_category_allowlist (
  category    TEXT PRIMARY KEY,
  notes       TEXT
);

CREATE TABLE IF NOT EXISTS bot15_blocked_channels (
  twitch_user_id TEXT PRIMARY KEY,
  reason         TEXT,
  blocked_at     TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMIT;
