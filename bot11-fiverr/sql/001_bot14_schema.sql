-- Bot 14 — Fiverr Gig Factory
-- Migration 001: initial schema (8 tables + indexes)
--
-- Applied against the shared Supabase project gatjiwtahvyyovbiwkvk.
-- All tables are bot11_* prefixed for isolation from other bots.

BEGIN;

-- ─── Gig pipeline ────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS bot11_gig_candidates (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  category TEXT NOT NULL,
  researched_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  supply_score FLOAT,
  demand_score FLOAT,
  ad_spend_score FLOAT,
  trend_direction TEXT CHECK (trend_direction IN ('rising','flat','declining')),
  competitor_median_price NUMERIC,
  suggested_title TEXT,
  suggested_price NUMERIC,
  suggested_packages JSONB,
  gate_decision TEXT CHECK (gate_decision IN ('approved','rejected','pending')),
  rejection_reason TEXT,
  UNIQUE(category, researched_at)
);

CREATE TABLE IF NOT EXISTS bot11_gigs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  candidate_id UUID REFERENCES bot11_gig_candidates(id),
  fiverr_gig_id TEXT,
  fiverr_url TEXT,
  title TEXT NOT NULL,
  status TEXT CHECK (status IN ('draft','approved','live','paused','killed')),
  tier_pricing JSONB,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  approved_at TIMESTAMPTZ,
  live_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS bot11_orders (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  gig_id UUID REFERENCES bot11_gigs(id),
  fiverr_order_id TEXT UNIQUE,
  buyer_username TEXT,
  tier TEXT,
  amount_usd NUMERIC,
  status TEXT CHECK (status IN ('received','drafting','awaiting_approval','delivered','completed','disputed')),
  delivery_payload JSONB,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  delivered_at TIMESTAMPTZ
);

-- ─── Distribution: accounts + posts ──────────────────────────────────────

CREATE TABLE IF NOT EXISTS bot11_accounts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  platform TEXT CHECK (platform IN ('linkedin','reddit','pinterest','instagram','x')),
  username TEXT NOT NULL,
  role TEXT CHECK (role IN ('primary','backup','dead')),
  created_at TIMESTAMPTZ DEFAULT NOW(),
  warmup_complete_at TIMESTAMPTZ,
  last_post_at TIMESTAMPTZ,
  daily_post_count INT DEFAULT 0,
  health_score FLOAT DEFAULT 1.0,
  banned_at TIMESTAMPTZ,
  session_data_encrypted TEXT,
  device_fingerprint JSONB,
  proxy_assigned TEXT,
  UNIQUE(platform, username)
);

CREATE TABLE IF NOT EXISTS bot11_posts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  account_id UUID REFERENCES bot11_accounts(id),
  gig_id UUID REFERENCES bot11_gigs(id),
  platform TEXT,
  content TEXT,
  media_urls TEXT[],
  posted_at TIMESTAMPTZ,
  post_url TEXT,
  status TEXT CHECK (status IN ('queued','posted','failed','human_queue')),
  fallback_attempts INT DEFAULT 0,
  error_log TEXT
);

-- ─── Resilience infrastructure ───────────────────────────────────────────

CREATE TABLE IF NOT EXISTS bot11_proxies (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  proxy_url TEXT UNIQUE,
  proxy_type TEXT CHECK (proxy_type IN ('http','socks4','socks5')),
  source TEXT CHECK (source IN ('proxyscrape','databay','vadim287')),
  country TEXT,
  last_checked TIMESTAMPTZ,
  is_alive BOOLEAN DEFAULT true,
  failure_count INT DEFAULT 0,
  assigned_to_account_id UUID REFERENCES bot11_accounts(id)
);

CREATE TABLE IF NOT EXISTS bot11_sessions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  account_id TEXT NOT NULL,
  session_cookies_encrypted TEXT,
  last_validated_at TIMESTAMPTZ,
  expires_at TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS idx_bot11_sessions_account ON bot11_sessions(account_id, last_validated_at DESC);

CREATE TABLE IF NOT EXISTS bot11_research_cache (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source TEXT CHECK (source IN ('fiverr','upwork','meta_ads','tiktok_creative','google_ads','google_trends','exploding_topics','reddit_pain')),
  query_hash TEXT NOT NULL,
  raw_data JSONB,
  fetched_at TIMESTAMPTZ DEFAULT NOW(),
  expires_at TIMESTAMPTZ,
  UNIQUE(source, query_hash)
);

-- ─── Indexes (hot-path lookups) ──────────────────────────────────────────

CREATE INDEX IF NOT EXISTS idx_bot11_accounts_platform_role
  ON bot11_accounts(platform, role);
CREATE INDEX IF NOT EXISTS idx_bot11_posts_account_posted
  ON bot11_posts(account_id, posted_at);
CREATE INDEX IF NOT EXISTS idx_bot11_proxies_alive
  ON bot11_proxies(is_alive, last_checked);
CREATE INDEX IF NOT EXISTS idx_bot11_research_cache_expires
  ON bot11_research_cache(expires_at);
CREATE INDEX IF NOT EXISTS idx_bot11_orders_status
  ON bot11_orders(status);

COMMIT;
