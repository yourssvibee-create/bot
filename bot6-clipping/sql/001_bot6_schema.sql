-- Bot 6 schema. Idempotent (CREATE TABLE IF NOT EXISTS). 7 tables + sessions.
-- Mirrors bot11 conventions: UUID PKs, TIMESTAMPTZ, TEXT for free-form labels.

-- ─── 1. Sources — tracked channels / streams / podcasts ──────────────────
CREATE TABLE IF NOT EXISTS bot6_sources (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  brand TEXT NOT NULL CHECK (brand IN ('viral_clips','gta6vault','controversies')),
  platform TEXT NOT NULL CHECK (platform IN ('youtube','twitch','podcast','reddit','tiktok')),
  source_handle TEXT NOT NULL,                     -- channel id, Twitch login, podcast RSS, subreddit, etc.
  display_name TEXT,
  country_code TEXT,                               -- US / UK / AU / NZ / CA
  priority INT DEFAULT 5,                          -- 1 (highest) — 10 (lowest)
  last_scraped_at TIMESTAMPTZ,
  last_new_content_at TIMESTAMPTZ,
  active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE (brand, platform, source_handle)
);

-- ─── 2. Candidates — raw clip windows with signal scores ─────────────────
CREATE TABLE IF NOT EXISTS bot6_candidates (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source_id UUID REFERENCES bot6_sources(id) ON DELETE SET NULL,
  brand TEXT NOT NULL,
  source_url TEXT NOT NULL,                        -- VOD / video / podcast episode URL
  window_start_sec INT NOT NULL,
  window_end_sec INT NOT NULL,
  audio_spike_score FLOAT DEFAULT 0,               -- signal 1 (dB delta, 0..1)
  chat_spike_score FLOAT DEFAULT 0,                -- signal 2 (msg/sec velocity, 0..1)
  keyword_hit_score FLOAT DEFAULT 0,               -- signal 3 (transcript regex + Groq)
  engagement_velocity FLOAT DEFAULT 0,             -- signal 4 (likes/min on source post)
  signals_met INT DEFAULT 0,                       -- ≥2 of 4 required to progress
  llm_virality_score FLOAT,                        -- Groq rating 0..1
  transcript_snippet TEXT,
  status TEXT CHECK (status IN ('scored','approved','rendered','posted','rejected','dead')) DEFAULT 'scored',
  rejection_reason TEXT,
  discovered_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_bot6_candidates_status ON bot6_candidates(status, discovered_at DESC);
CREATE INDEX IF NOT EXISTS idx_bot6_candidates_brand ON bot6_candidates(brand, status);

-- ─── 3. Clips — approved + rendered deliverables ─────────────────────────
CREATE TABLE IF NOT EXISTS bot6_clips (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  candidate_id UUID REFERENCES bot6_candidates(id) ON DELETE SET NULL,
  brand TEXT NOT NULL,
  title TEXT,                                      -- LLM-generated short title
  hook_variants JSONB,                             -- [{hook, thumbnail_path, caption}, ...] (3 per clip)
  video_path TEXT,                                 -- local/artifact path to vertical MP4
  duration_sec INT,
  thumbnail_paths TEXT[],                          -- 6 variants
  burn_in_caption_srt TEXT,                        -- caption file baked into clip
  rendered_at TIMESTAMPTZ,
  approved_at TIMESTAMPTZ,
  approved_by TEXT,
  status TEXT CHECK (status IN ('rendering','ready','posted','failed')) DEFAULT 'rendering'
);

-- ─── 4. Accounts — 12 posting accounts (3 brands × 4 platforms) ──────────
CREATE TABLE IF NOT EXISTS bot6_accounts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  brand TEXT NOT NULL,
  platform TEXT NOT NULL CHECK (platform IN ('youtube','tiktok','instagram','facebook')),
  handle TEXT NOT NULL,
  email TEXT,                                      -- viralclips@ / gta6vault@ / hottakes@
  warmup_started_at TIMESTAMPTZ,
  warmup_complete_at TIMESTAMPTZ,
  daily_post_count INT DEFAULT 0,
  health_score FLOAT DEFAULT 1.0,
  banned_at TIMESTAMPTZ,
  session_data_encrypted TEXT,
  proxy_assigned TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE (brand, platform, handle)
);

-- ─── 5. Posts — every attempt across all 12 accounts ─────────────────────
CREATE TABLE IF NOT EXISTS bot6_posts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  clip_id UUID REFERENCES bot6_clips(id) ON DELETE SET NULL,
  account_id UUID REFERENCES bot6_accounts(id) ON DELETE SET NULL,
  platform TEXT NOT NULL,
  variant TEXT,                                    -- which hook A/B/C
  posted_at TIMESTAMPTZ,
  post_url TEXT,
  external_post_id TEXT,
  caption TEXT,
  status TEXT CHECK (status IN ('queued','posted','failed','human_queue','removed')) DEFAULT 'queued',
  views INT DEFAULT 0,
  likes INT DEFAULT 0,
  comments INT DEFAULT 0,
  shares INT DEFAULT 0,
  last_metric_at TIMESTAMPTZ,
  fallback_attempts INT DEFAULT 0,
  error_log TEXT
);
CREATE INDEX IF NOT EXISTS idx_bot6_posts_status ON bot6_posts(status, posted_at DESC);
CREATE INDEX IF NOT EXISTS idx_bot6_posts_clip ON bot6_posts(clip_id);

-- ─── 6. Bounties — enrolled Whop programs + payout tracking ──────────────
CREATE TABLE IF NOT EXISTS bot6_bounties (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_slug TEXT NOT NULL UNIQUE,                -- kai_cenat / xqc / theo_von / ...
  whop_program_id TEXT,
  creator_name TEXT,
  payout_per_1000_views NUMERIC(8,4),
  min_views_threshold INT,
  enrolled_at TIMESTAMPTZ DEFAULT NOW(),
  active BOOLEAN DEFAULT TRUE,
  rules_notes TEXT
);

CREATE TABLE IF NOT EXISTS bot6_bounty_claims (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  bounty_id UUID REFERENCES bot6_bounties(id) ON DELETE SET NULL,
  post_id UUID REFERENCES bot6_posts(id) ON DELETE SET NULL,
  views_at_claim INT,
  claimed_amount NUMERIC(10,2),
  payout_status TEXT CHECK (payout_status IN ('submitted','approved','rejected','paid')) DEFAULT 'submitted',
  claimed_at TIMESTAMPTZ DEFAULT NOW(),
  paid_at TIMESTAMPTZ
);

-- ─── 7. Rejected candidates — audit trail ────────────────────────────────
CREATE TABLE IF NOT EXISTS bot6_rejected (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  candidate_id UUID REFERENCES bot6_candidates(id) ON DELETE SET NULL,
  rejected_by TEXT NOT NULL,                        -- 'gate' / 'telegram' / 'account_health' / ...
  reason TEXT,
  signals_snapshot JSONB,
  rejected_at TIMESTAMPTZ DEFAULT NOW()
);

-- ─── Session storage (shared pattern: free-text account_id) ──────────────
CREATE TABLE IF NOT EXISTS bot6_sessions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  account_id TEXT NOT NULL,                        -- e.g. 'viral_clips_tiktok', 'gta6vault_youtube'
  session_cookies_encrypted TEXT,
  last_validated_at TIMESTAMPTZ,
  expires_at TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS idx_bot6_sessions_account ON bot6_sessions(account_id, last_validated_at DESC);
