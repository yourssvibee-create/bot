-- Bot 19 — Twitch Analytics + Pitcher
-- Migration 001: initial schema (5 tables + indexes)

BEGIN;

CREATE TABLE IF NOT EXISTS bot19_streamers (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  twitch_user_id  TEXT NOT NULL UNIQUE,
  login           TEXT NOT NULL,
  display_name    TEXT,
  email           TEXT,
  broadcaster_lang TEXT,
  country         TEXT,
  follower_count  INT NOT NULL DEFAULT 0,
  avg_viewers_30d NUMERIC(10,2),
  peak_viewers_30d INT,
  follower_growth_30d INT,
  game_mix_jsonb  JSONB,
  prime_hours_jsonb JSONB,
  last_scraped_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  status          TEXT NOT NULL DEFAULT 'new'
                    CHECK (status IN ('new','enriched','pitched','subscribed','opted_out','bounced'))
);
CREATE INDEX IF NOT EXISTS ix_bot19_streamers_status ON bot19_streamers (status, follower_count DESC);
CREATE INDEX IF NOT EXISTS ix_bot19_streamers_country ON bot19_streamers (country, status);

CREATE TABLE IF NOT EXISTS bot19_reports (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  streamer_id     UUID NOT NULL REFERENCES bot19_streamers(id) ON DELETE CASCADE,
  pdf_path        TEXT,
  highlights_jsonb JSONB,
  pitch_draft     TEXT,
  llm_provider    TEXT,
  built_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  approved_at     TIMESTAMPTZ,
  status          TEXT NOT NULL DEFAULT 'pending'
                    CHECK (status IN ('pending','approved','rejected','sent'))
);
CREATE INDEX IF NOT EXISTS ix_bot19_reports_status ON bot19_reports (status, built_at);
CREATE INDEX IF NOT EXISTS ix_bot19_reports_streamer ON bot19_reports (streamer_id);

CREATE TABLE IF NOT EXISTS bot19_pitches (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  streamer_id     UUID NOT NULL REFERENCES bot19_streamers(id) ON DELETE CASCADE,
  report_id       UUID REFERENCES bot19_reports(id),
  channel         TEXT NOT NULL CHECK (channel IN ('email','twitch_dm')),
  provider_id     TEXT,
  sent_at         TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  opened_at       TIMESTAMPTZ,
  clicked_at      TIMESTAMPTZ,
  replied_at      TIMESTAMPTZ,
  bounced         BOOLEAN NOT NULL DEFAULT FALSE,
  UNIQUE (streamer_id, channel, sent_at)
);

CREATE TABLE IF NOT EXISTS bot19_subscribers (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  streamer_id     UUID NOT NULL REFERENCES bot19_streamers(id) ON DELETE CASCADE,
  stripe_customer_id TEXT NOT NULL UNIQUE,
  stripe_sub_id   TEXT NOT NULL UNIQUE,
  plan_price_cents INT NOT NULL DEFAULT 2900,
  status          TEXT NOT NULL DEFAULT 'active'
                    CHECK (status IN ('active','past_due','canceled','trialing')),
  subscribed_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  canceled_at     TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS bot19_metrics (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  day             DATE NOT NULL,
  active_subs     INT NOT NULL DEFAULT 0,
  mrr_cents       BIGINT NOT NULL DEFAULT 0,
  pitches_sent   INT NOT NULL DEFAULT 0,
  replies         INT NOT NULL DEFAULT 0,
  signups         INT NOT NULL DEFAULT 0,
  churn           INT NOT NULL DEFAULT 0,
  UNIQUE (day)
);

COMMIT;
