-- Bot 5 — Faceless Video Factory
-- Migration 001: initial schema (7 tables + indexes)
--
-- Applied against the shared Supabase project gatjiwtahvyyovbiwkvk.
-- All tables are bot5_* prefixed for isolation from other bots.

BEGIN;

-- ─── 1. Niches (one row per channel) ────────────────────────────────────
CREATE TABLE IF NOT EXISTS bot5_niches (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  slug TEXT UNIQUE NOT NULL,
  title TEXT NOT NULL,
  yt_channel_id TEXT,
  voice_edge TEXT,           -- edge-tts voice name, e.g. en-US-GuyNeural
  voice_xtts_sample TEXT,    -- path to XTTS-v2 reference wav
  virality_threshold INT DEFAULT 70,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ─── 2. Topics (discovery output) ───────────────────────────────────────
CREATE TABLE IF NOT EXISTS bot5_topics (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  niche_id UUID REFERENCES bot5_niches(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  source TEXT CHECK (source IN ('yt_suggest','reddit','pytrends','manual')),
  demand_score FLOAT,
  competition_score FLOAT,
  ranked_score FLOAT,
  status TEXT CHECK (status IN ('new','picked','rejected','used')) DEFAULT 'new',
  discovered_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(niche_id, title)
);
CREATE INDEX IF NOT EXISTS idx_bot5_topics_status ON bot5_topics(status, ranked_score DESC);

-- ─── 3. Scripts (one per video) ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS bot5_scripts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  topic_id UUID REFERENCES bot5_topics(id) ON DELETE CASCADE,
  format TEXT CHECK (format IN ('short','longform')) NOT NULL,
  body TEXT NOT NULL,
  beats JSONB NOT NULL,       -- [{beat: "hook", seconds: 3, text: ...}, ...]
  word_count INT,
  virality_check JSONB,       -- gate output
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ─── 4. Assets (TTS wavs + visual slides, keyed to script) ──────────────
CREATE TABLE IF NOT EXISTS bot5_assets (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  script_id UUID REFERENCES bot5_scripts(id) ON DELETE CASCADE,
  kind TEXT CHECK (kind IN ('voice','slide','caption_srt','thumbnail')) NOT NULL,
  path TEXT NOT NULL,
  meta JSONB,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_bot5_assets_script ON bot5_assets(script_id, kind);

-- ─── 5. Renders (final mp4 per script; gate result) ─────────────────────
CREATE TABLE IF NOT EXISTS bot5_renders (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  script_id UUID REFERENCES bot5_scripts(id) ON DELETE CASCADE,
  path TEXT NOT NULL,
  duration_sec FLOAT,
  width INT,
  height INT,
  gate_passed BOOLEAN DEFAULT FALSE,
  gate_score INT,
  gate_reasons JSONB,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ─── 6. Uploads (per-platform upload status) ────────────────────────────
CREATE TABLE IF NOT EXISTS bot5_uploads (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  render_id UUID REFERENCES bot5_renders(id) ON DELETE CASCADE,
  platform TEXT CHECK (platform IN ('youtube','tiktok','ig_reels')) NOT NULL,
  external_id TEXT,
  url TEXT,
  status TEXT CHECK (status IN ('queued','awaiting_approval','approved','uploaded','failed','rejected')) DEFAULT 'queued',
  approval_message_id BIGINT,
  uploaded_at TIMESTAMPTZ,
  failure_reason TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_bot5_uploads_status ON bot5_uploads(status);

-- ─── 7. Metrics (post-publish poll) ─────────────────────────────────────
CREATE TABLE IF NOT EXISTS bot5_metrics (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  upload_id UUID REFERENCES bot5_uploads(id) ON DELETE CASCADE,
  polled_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  views BIGINT,
  likes BIGINT,
  comments BIGINT,
  retention_pct FLOAT,
  ctr_pct FLOAT,
  UNIQUE(upload_id, polled_at)
);
CREATE INDEX IF NOT EXISTS idx_bot5_metrics_upload ON bot5_metrics(upload_id, polled_at DESC);

COMMIT;
