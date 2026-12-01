-- Bot 3 — Digital Product Factory
-- Migration 001: 6 tables + indexes
--
-- Shared Supabase project gatjiwtahvyyovbiwkvk. All tables bot3_* prefixed.

BEGIN;

-- ─── 1. Opportunities ──────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS bot3_opportunities (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source TEXT CHECK (source IN ('gumroad','whop','lemonsqueezy','etsy','envato','producthunt','reddit')) NOT NULL,
  external_id TEXT,
  title TEXT NOT NULL,
  category TEXT,
  raw JSONB NOT NULL,
  observed_price NUMERIC,
  observed_sales INT,
  first_seen_at TIMESTAMPTZ DEFAULT NOW(),
  velocity_score FLOAT,
  price_score FLOAT,
  cloneability_score FLOAT,
  saturation_score FLOAT,
  keyword_score FLOAT,
  score FLOAT,
  status TEXT CHECK (status IN ('new','scored','picked','rejected','generated')) DEFAULT 'new',
  UNIQUE(source, external_id)
);
CREATE INDEX IF NOT EXISTS idx_bot3_opps_status ON bot3_opportunities(status, score DESC);

-- ─── 2. Products (generated) ────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS bot3_products (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  opportunity_id UUID REFERENCES bot3_opportunities(id),
  title TEXT NOT NULL,
  category TEXT,
  content_outline JSONB,
  content_simhash BIGINT,       -- 64-bit SimHash for dup check
  asset_paths JSONB,            -- {cover, promo_video, pdf, zip, pptx, ...}
  price_tiers JSONB,            -- {basic:{price,...}, standard:{...}, premium:{...}}
  listing_copy JSONB,           -- {gumroad:{title,...}, whop:{...}, lemonsqueezy:{...}}
  status TEXT CHECK (status IN ('draft','approved','live','paused','killed')) DEFAULT 'draft',
  created_at TIMESTAMPTZ DEFAULT NOW(),
  listed_at TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS idx_bot3_products_simhash ON bot3_products(content_simhash);

-- ─── 3. Listings (per marketplace) ──────────────────────────────────────
CREATE TABLE IF NOT EXISTS bot3_listings (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  product_id UUID REFERENCES bot3_products(id) ON DELETE CASCADE,
  marketplace TEXT CHECK (marketplace IN ('gumroad','whop','lemonsqueezy')) NOT NULL,
  external_product_id TEXT,
  url TEXT,
  status TEXT CHECK (status IN ('queued','awaiting_approval','approved','live','failed')) DEFAULT 'queued',
  listed_at TIMESTAMPTZ,
  failure_reason TEXT,
  UNIQUE(product_id, marketplace)
);
CREATE INDEX IF NOT EXISTS idx_bot3_listings_status ON bot3_listings(status);

-- ─── 4. Sales ──────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS bot3_sales (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  listing_id UUID REFERENCES bot3_listings(id) ON DELETE CASCADE,
  marketplace TEXT NOT NULL,
  external_sale_id TEXT UNIQUE,
  buyer_email TEXT,
  amount_usd NUMERIC,
  currency TEXT DEFAULT 'USD',
  tier TEXT CHECK (tier IN ('basic','standard','premium')),
  sold_at TIMESTAMPTZ DEFAULT NOW(),
  refunded_at TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS idx_bot3_sales_sold_at ON bot3_sales(sold_at DESC);

-- ─── 5. F5Bot alerts ───────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS bot3_f5bot_alerts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  keyword TEXT NOT NULL,
  platform TEXT CHECK (platform IN ('reddit','hackernews','twitter')) NOT NULL,
  external_url TEXT,
  external_id TEXT,
  snippet TEXT,
  suggested_reply TEXT,
  product_id UUID REFERENCES bot3_products(id),
  status TEXT CHECK (status IN ('new','approved','rejected','replied','failed')) DEFAULT 'new',
  received_at TIMESTAMPTZ DEFAULT NOW(),
  replied_at TIMESTAMPTZ,
  UNIQUE(platform, external_id)
);
CREATE INDEX IF NOT EXISTS idx_bot3_f5bot_status ON bot3_f5bot_alerts(status, received_at DESC);

-- ─── 6. Rejected (audit trail) ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS bot3_rejected (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  opportunity_id UUID REFERENCES bot3_opportunities(id),
  reason TEXT NOT NULL,
  detail JSONB,
  rejected_at TIMESTAMPTZ DEFAULT NOW()
);

COMMIT;
