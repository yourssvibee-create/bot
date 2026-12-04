-- Bot 13 — Etsy POD Factory schema
-- Apply via: psql $DATABASE_URL -f sql/schema.sql

create extension if not exists pgcrypto;

-- ─── Niche rotation queue ─────────────────────────────────────────────
create table if not exists bot10_niches (
  id              uuid primary key default gen_random_uuid(),
  slug            text unique not null,
  category        text not null,                     -- pet / sports / hobby / meme / christian / retirement / mom / teacher / nurse / dad_jokes
  priority        int  not null default 50,          -- higher = pulled more often
  cadence_hours   int  not null default 24,
  last_run_at     timestamptz,
  trust_score     int  not null default 50,          -- 0..100; drives auto-approve
  is_paused       boolean not null default false,
  metadata        jsonb not null default '{}',
  created_at      timestamptz not null default now()
);
create index if not exists idx_bot10_niches_pull on bot10_niches (is_paused, last_run_at nulls first, priority desc);

-- ─── Generated designs ────────────────────────────────────────────────
create table if not exists bot10_designs (
  id              uuid primary key default gen_random_uuid(),
  niche_id        uuid references bot10_niches(id) on delete set null,
  angle           text not null,                     -- typography | illustrated | retro | minimalist
  flux_prompt     text not null,
  concept         text,
  asset_path      text,                              -- storage key for 4500×5400 PNG
  simhash         bigint,                            -- for dedup
  trademark_safe  boolean,
  trademark_notes jsonb default '{}',
  score           int,                               -- Groq composite score
  status          text not null default 'draft',     -- draft | pending_approval | approved | rejected | listed
  rejection_reason text,
  created_at      timestamptz not null default now(),
  approved_at     timestamptz
);
create index if not exists idx_bot10_designs_status on bot10_designs (status, created_at);
create index if not exists idx_bot10_designs_simhash on bot10_designs (simhash);

-- ─── Etsy listings ────────────────────────────────────────────────────
create table if not exists bot10_listings (
  id                uuid primary key default gen_random_uuid(),
  design_id         uuid not null references bot10_designs(id) on delete cascade,
  etsy_listing_id   bigint unique,
  printify_product_ids jsonb not null default '[]',  -- [{product_type, printify_id}, ...]
  title             text not null,
  description       text,
  tags              text[] not null default '{}',
  price_usd         numeric(8,2),
  product_types     text[] not null default '{}',    -- shirt, mug, tote, poster, sticker
  status            text not null default 'draft',   -- draft | live | killed | sold_out
  views             int not null default 0,
  favorites         int not null default 0,
  sales             int not null default 0,
  published_at      timestamptz,
  killed_at         timestamptz,
  last_metrics_at   timestamptz
);
create index if not exists idx_bot10_listings_status on bot10_listings (status, published_at);

-- ─── Etsy orders → Printify dispatch ──────────────────────────────────
create table if not exists bot10_orders (
  id                   uuid primary key default gen_random_uuid(),
  etsy_order_id        bigint unique not null,
  etsy_listing_id      bigint,
  listing_id           uuid references bot10_listings(id) on delete set null,
  buyer_country        text,
  total_usd            numeric(8,2),
  printify_order_id    text,
  dispatch_state       text not null default 'received',  -- received | dispatched | in_production | shipped | delivered | failed
  tracking_number      text,
  carrier              text,
  failure_reason       text,
  received_at          timestamptz not null default now(),
  dispatched_at        timestamptz,
  shipped_at           timestamptz,
  payload              jsonb not null default '{}'
);
create index if not exists idx_bot10_orders_state on bot10_orders (dispatch_state, received_at);

-- ─── Rejected concepts audit (trademark, low score, dup) ──────────────
create table if not exists bot10_rejected (
  id            uuid primary key default gen_random_uuid(),
  design_id     uuid references bot10_designs(id) on delete set null,
  reason        text not null,                       -- trademark | low_score | duplicate | safety | other
  details       jsonb not null default '{}',
  created_at    timestamptz not null default now()
);

-- ─── Keyword cache (eRank / Marmalead / manual) ───────────────────────
create table if not exists bot10_keywords (
  keyword         text primary key,
  niche_slug      text,
  search_volume   int,
  competition     int,
  avg_price_usd   numeric(8,2),
  seasonality     jsonb default '{}',                -- monthly index
  source          text,                              -- erank | marmalead | pinterest_trends | google_trends
  fetched_at      timestamptz not null default now()
);
create index if not exists idx_bot10_keywords_niche on bot10_keywords (niche_slug, search_volume desc nulls last);

-- ─── Social fan-out tracking (Bot 2 posts for Bot 13 listings) ────────
create table if not exists bot10_social_posts (
  id              uuid primary key default gen_random_uuid(),
  listing_id      uuid references bot10_listings(id) on delete cascade,
  channel         text not null,                     -- pinterest | instagram | tiktok | twitter | facebook
  variant         text,                              -- pin_shirt | pin_mug | ig_carousel | reel | tiktok_reveal | ...
  external_id     text,
  copy_used       text,
  status          text not null default 'queued',    -- queued | posted | failed | skipped_dry_run
  engagement      jsonb not null default '{}',       -- {saves, likes, clicks, ...}
  posted_at       timestamptz,
  engagement_pulled_at timestamptz,
  error_message   text
);
create index if not exists idx_bot10_social_listing on bot10_social_posts (listing_id, channel);
create index if not exists idx_bot10_social_queue on bot10_social_posts (status, posted_at);
