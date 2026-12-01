-- Bot 4 — Dropshipping Engine
-- Migration 001: 7 tables + indexes
--
-- Shared Supabase project gatjiwtahvyyovbiwkvk. All tables bot4_* prefixed.

BEGIN;

-- ─── 1. Opportunities (raw scraped signals) ─────────────────────────────
CREATE TABLE IF NOT EXISTS bot4_opportunities (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source TEXT CHECK (source IN ('tiktok_cc','meta_ads','aliexpress_dsc','cj_winners','amazon_movers','tt_shop','reddit','pytrends')) NOT NULL,
  external_id TEXT,
  title TEXT NOT NULL,
  raw JSONB NOT NULL,
  market TEXT,
  first_seen_at TIMESTAMPTZ DEFAULT NOW(),
  ad_running_days INT,
  supplier_cost NUMERIC,
  retail_price NUMERIC,
  margin_ratio NUMERIC,
  saturation_score FLOAT,
  score FLOAT,
  legal_risk JSONB,
  status TEXT CHECK (status IN ('new','scored','matched','approved','rejected','listed')) DEFAULT 'new',
  UNIQUE(source, external_id)
);
CREATE INDEX IF NOT EXISTS idx_bot4_opportunities_status ON bot4_opportunities(status, score DESC);

-- ─── 2. Products (approved + listed) ────────────────────────────────────
CREATE TABLE IF NOT EXISTS bot4_products (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  opportunity_id UUID REFERENCES bot4_opportunities(id),
  shopify_product_id TEXT,
  handle TEXT,
  title TEXT NOT NULL,
  description TEXT,
  images JSONB,
  videos JSONB,
  variants JSONB,
  tier_pricing JSONB,
  supplier_id UUID,
  landing_page_slug TEXT,
  status TEXT CHECK (status IN ('draft','approved','live','paused','killed')) DEFAULT 'draft',
  created_at TIMESTAMPTZ DEFAULT NOW(),
  listed_at TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS idx_bot4_products_status ON bot4_products(status);

-- ─── 3. Suppliers (product-supplier mapping with fallback chain) ────────
CREATE TABLE IF NOT EXISTS bot4_suppliers (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  product_id UUID REFERENCES bot4_products(id) ON DELETE CASCADE,
  provider TEXT CHECK (provider IN ('cj','printify','zendrop','aliexpress')) NOT NULL,
  provider_product_id TEXT NOT NULL,
  warehouse TEXT,
  unit_cost NUMERIC,
  ship_eta_days INT,
  stock_qty INT,
  preference INT NOT NULL,         -- 1=primary, 2=secondary, ...
  last_checked_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(product_id, provider)
);
CREATE INDEX IF NOT EXISTS idx_bot4_suppliers_product ON bot4_suppliers(product_id, preference);

-- ─── 4. Orders ──────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS bot4_orders (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  product_id UUID REFERENCES bot4_products(id),
  shopify_order_id TEXT UNIQUE,
  stripe_payment_intent TEXT,
  customer_email TEXT,
  customer_country TEXT,
  shipping_address JSONB,
  amount_usd NUMERIC,
  status TEXT CHECK (status IN ('received','awaiting_approval','approved','dispatched','in_transit','delivered','refunded','disputed')) DEFAULT 'received',
  supplier_order_id TEXT,
  supplier_provider TEXT,
  tracking_number TEXT,
  tracking_carrier TEXT,
  approval_message_id BIGINT,
  received_at TIMESTAMPTZ DEFAULT NOW(),
  approved_at TIMESTAMPTZ,
  dispatched_at TIMESTAMPTZ,
  failure_reason TEXT
);
CREATE INDEX IF NOT EXISTS idx_bot4_orders_status ON bot4_orders(status, received_at DESC);

-- ─── 5. Landing pages (Vercel deploy registry) ──────────────────────────
CREATE TABLE IF NOT EXISTS bot4_landing_pages (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  product_id UUID REFERENCES bot4_products(id) ON DELETE CASCADE,
  slug TEXT UNIQUE NOT NULL,
  vercel_deployment_id TEXT,
  url TEXT,
  seo_title TEXT,
  seo_description TEXT,
  schema_org JSONB,
  deployed_at TIMESTAMPTZ DEFAULT NOW()
);

-- ─── 6. Refunds + disputes ──────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS bot4_refunds (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  order_id UUID REFERENCES bot4_orders(id) ON DELETE CASCADE,
  kind TEXT CHECK (kind IN ('refund','dispute','chargeback')) NOT NULL,
  amount_usd NUMERIC,
  reason TEXT,
  stripe_dispute_id TEXT,
  status TEXT CHECK (status IN ('open','won','lost','resolved')) DEFAULT 'open',
  opened_at TIMESTAMPTZ DEFAULT NOW(),
  resolved_at TIMESTAMPTZ
);

-- ─── 7. Rejected (audit trail) ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS bot4_rejected (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  opportunity_id UUID REFERENCES bot4_opportunities(id),
  reason TEXT NOT NULL,
  detail JSONB,
  rejected_at TIMESTAMPTZ DEFAULT NOW()
);

COMMIT;
