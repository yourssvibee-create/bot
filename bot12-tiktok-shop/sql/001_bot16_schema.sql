-- Bot 16 — TikTok Shop Affiliate
-- Migration 001: initial schema (7 tables + indexes)

BEGIN;

CREATE TABLE IF NOT EXISTS bot12_products (
  id                        UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tts_product_id            TEXT NOT NULL UNIQUE,
  market                    TEXT NOT NULL,
  product_url               TEXT,
  cover_image_url           TEXT,
  title                     TEXT,
  price                     NUMERIC(10,2),
  commission_pct            NUMERIC(6,4),
  commission_absolute       NUMERIC(10,2),
  orders_7d                 INT,
  creators_already_pushing  INT,
  seller_shop_id            TEXT,
  score                     INT,
  status                    TEXT NOT NULL DEFAULT 'new'
                              CHECK (status IN ('new','queued','generating','posted','killed','rejected')),
  scraped_at                TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  selected_at               TIMESTAMPTZ,
  killed_at                 TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS ix_bot12_products_status ON bot12_products (status, score DESC NULLS LAST);
CREATE INDEX IF NOT EXISTS ix_bot12_products_market_scraped ON bot12_products (market, scraped_at DESC);

CREATE TABLE IF NOT EXISTS bot12_affiliate_links (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  product_id      UUID NOT NULL REFERENCES bot12_products(id) ON DELETE CASCADE,
  account_handle  TEXT NOT NULL,
  short_url       TEXT NOT NULL,
  minted_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (product_id, account_handle)
);

CREATE TABLE IF NOT EXISTS bot12_videos (
  id                 UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  product_id         UUID NOT NULL REFERENCES bot12_products(id) ON DELETE CASCADE,
  angle              TEXT NOT NULL CHECK (angle IN ('demo','problem_solution','stat_shock')),
  script             TEXT,
  voice_path         TEXT,
  video_path         TEXT,
  thumbnails_jsonb   JSONB,
  rendered_at        TIMESTAMPTZ,
  approved_at        TIMESTAMPTZ,
  status             TEXT NOT NULL DEFAULT 'pending'
                       CHECK (status IN ('pending','approved','posted','failed'))
);
CREATE INDEX IF NOT EXISTS ix_bot12_videos_status ON bot12_videos (status, approved_at);
CREATE INDEX IF NOT EXISTS ix_bot12_videos_product ON bot12_videos (product_id);

CREATE TABLE IF NOT EXISTS bot12_accounts (
  id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  handle              TEXT NOT NULL,
  platform            TEXT NOT NULL CHECK (platform IN ('tiktok','ig_reels','yt_shorts','fb_reels')),
  session_store_key   TEXT,
  peak_time_hour      INT CHECK (peak_time_hour BETWEEN 0 AND 23),
  trust_flag          BOOLEAN NOT NULL DEFAULT FALSE,
  health_score        NUMERIC(4,2) NOT NULL DEFAULT 1.00,
  last_post_at        TIMESTAMPTZ,
  UNIQUE (handle, platform)
);

CREATE TABLE IF NOT EXISTS bot12_posts (
  id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  video_id          UUID NOT NULL REFERENCES bot12_videos(id) ON DELETE CASCADE,
  account_handle    TEXT NOT NULL,
  platform          TEXT NOT NULL,
  platform_post_id  TEXT,
  post_url          TEXT,
  posted_at         TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  views             INT NOT NULL DEFAULT 0,
  likes             INT NOT NULL DEFAULT 0,
  comments          INT NOT NULL DEFAULT 0,
  saves             INT NOT NULL DEFAULT 0,
  link_clicks       INT NOT NULL DEFAULT 0,
  last_metric_at    TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS ix_bot12_posts_video ON bot12_posts (video_id);
CREATE INDEX IF NOT EXISTS ix_bot12_posts_account_platform ON bot12_posts (account_handle, platform, posted_at DESC);
CREATE INDEX IF NOT EXISTS ix_bot12_posts_recent ON bot12_posts (posted_at DESC);

CREATE TABLE IF NOT EXISTS bot12_commissions (
  id                    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  post_id               UUID REFERENCES bot12_posts(id) ON DELETE SET NULL,
  product_id            UUID REFERENCES bot12_products(id) ON DELETE SET NULL,
  tts_order_id          TEXT NOT NULL UNIQUE,
  commission_amount     NUMERIC(10,2),
  currency              TEXT,
  attributed_at         TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  paid_out_at           TIMESTAMPTZ,
  tts_payout_batch_id   TEXT
);
CREATE INDEX IF NOT EXISTS ix_bot12_commissions_post ON bot12_commissions (post_id);

CREATE TABLE IF NOT EXISTS bot12_rejected (
  id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  product_id   UUID REFERENCES bot12_products(id) ON DELETE CASCADE,
  reason       TEXT,
  rejected_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMIT;
