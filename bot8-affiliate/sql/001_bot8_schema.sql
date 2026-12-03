-- Bot 8 — Affiliate Engine
-- Migration 001: initial schema (8 tables + indexes)
--
-- Applied against the shared Supabase project. All tables are bot8_*
-- prefixed for isolation.

BEGIN;

-- ─── Prospect pipeline ──────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS bot8_prospects (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  platform        TEXT NOT NULL,
  handle          TEXT NOT NULL,
  profile_url     TEXT,
  follower_count  INT,
  engagement_rate FLOAT,
  niche           TEXT,
  score           INT,
  email           TEXT,
  timezone        TEXT,
  last_post_at    TIMESTAMPTZ,
  last_contacted_at TIMESTAMPTZ,
  status          TEXT NOT NULL DEFAULT 'new'
                    CHECK (status IN ('new','queued','contacted','replied','converted','rejected')),
  scraped_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (platform, handle)
);
CREATE INDEX IF NOT EXISTS ix_bot8_prospects_status_score ON bot8_prospects (status, score DESC NULLS LAST);
CREATE INDEX IF NOT EXISTS ix_bot8_prospects_scraped_at ON bot8_prospects (scraped_at DESC);

-- ─── Outbound DMs ───────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS bot8_outreach (
  id                    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  prospect_id           UUID NOT NULL REFERENCES bot8_prospects(id) ON DELETE CASCADE,
  platform              TEXT NOT NULL,
  touch_number          INT  NOT NULL CHECK (touch_number BETWEEN 1 AND 3),
  message               TEXT NOT NULL,
  drafted_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  approved_at           TIMESTAMPTZ,
  rejected_at           TIMESTAMPTZ,
  sent_at               TIMESTAMPTZ,
  sent_via_account      TEXT,
  reply                 TEXT,
  reply_classification  TEXT CHECK (reply_classification IN ('yes','maybe','no','ignored','skipped')),
  replied_at            TIMESTAMPTZ,
  failed_reason         TEXT
);
CREATE INDEX IF NOT EXISTS ix_bot8_outreach_prospect ON bot8_outreach (prospect_id, touch_number);
CREATE INDEX IF NOT EXISTS ix_bot8_outreach_pending ON bot8_outreach (sent_at) WHERE reply_classification IS NULL;

-- ─── Opt-outs ───────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS bot8_optouts (
  prospect_id UUID PRIMARY KEY REFERENCES bot8_prospects(id) ON DELETE CASCADE,
  reason      TEXT,
  added_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─── Affiliates ─────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS bot8_affiliates (
  id                         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  prospect_id                UUID REFERENCES bot8_prospects(id) ON DELETE SET NULL,
  email                      TEXT NOT NULL UNIQUE,
  stripe_connect_account_id  TEXT UNIQUE,
  tracking_code              TEXT NOT NULL UNIQUE,
  dashboard_login            TEXT,
  onboarded_at               TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  welcome_sent_at            TIMESTAMPTZ,
  welcome_sent               BOOLEAN NOT NULL DEFAULT FALSE,
  status                     TEXT NOT NULL DEFAULT 'pending_onboarding'
                               CHECK (status IN ('pending_onboarding','active','dormant','suspended')),
  last_active_at             TIMESTAMPTZ
);

-- ─── Conversions (Ominvo signups via tracking code) ─────────────────────

CREATE TABLE IF NOT EXISTS bot8_conversions (
  id                   UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  affiliate_id         UUID NOT NULL REFERENCES bot8_affiliates(id) ON DELETE CASCADE,
  ominvo_customer_id   TEXT NOT NULL UNIQUE,
  tier                 TEXT,
  monthly_amount       NUMERIC(10,2),
  converted_at         TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  first_payment_at     TIMESTAMPTZ,
  is_still_subscribed  BOOLEAN NOT NULL DEFAULT TRUE
);
CREATE INDEX IF NOT EXISTS ix_bot8_conversions_affiliate ON bot8_conversions (affiliate_id, converted_at DESC);

-- ─── Payments (Stripe invoice.payment_succeeded → mirrored for MRR) ────

CREATE TABLE IF NOT EXISTS bot8_payments (
  id                 UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  ominvo_customer_id TEXT NOT NULL,
  amount_usd         NUMERIC(10,2) NOT NULL,
  stripe_event_id    TEXT UNIQUE,
  paid_at            TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_bot8_payments_customer ON bot8_payments (ominvo_customer_id, paid_at DESC);

-- ─── Monthly payouts ────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS bot8_payouts (
  id                 UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  batch_id           UUID NOT NULL,
  affiliate_id       UUID NOT NULL REFERENCES bot8_affiliates(id) ON DELETE CASCADE,
  period_start       DATE NOT NULL,
  period_end         DATE NOT NULL,
  total_commission   NUMERIC(10,2) NOT NULL,
  stripe_transfer_id TEXT UNIQUE,
  status             TEXT NOT NULL DEFAULT 'pending'
                       CHECK (status IN ('pending','approved','paid','failed','held')),
  failure_reason     TEXT,
  approved_at        TIMESTAMPTZ,
  paid_at            TIMESTAMPTZ,
  UNIQUE (affiliate_id, period_start, period_end)
);
CREATE INDEX IF NOT EXISTS ix_bot8_payouts_batch ON bot8_payouts (batch_id);

-- ─── Audit: rejected prospects ──────────────────────────────────────────

CREATE TABLE IF NOT EXISTS bot8_rejected (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  prospect_id UUID REFERENCES bot8_prospects(id) ON DELETE CASCADE,
  reason      TEXT,
  rejected_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMIT;
