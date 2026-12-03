-- shared/virality — trending audio cache
-- Populated hourly by shared.virality.trending_audio_fetcher.
-- Read by every bot's audio picker before a reel/short is rendered.

BEGIN;

CREATE TABLE IF NOT EXISTS shared_trending_audio (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  platform TEXT NOT NULL CHECK (platform IN ('tiktok','youtube','capcut')),
  sound_id TEXT NOT NULL,                    -- platform-native id or stable slug
  title TEXT,
  author TEXT,
  external_url TEXT,
  duration_sec INTEGER,
  use_count_24h BIGINT DEFAULT 0,            -- rank signal; higher = more trending
  rank INTEGER,                              -- 1-based rank within the fetch window
  mood_tags TEXT[] DEFAULT '{}',             -- ['eerie','cinematic','ambient',...]
  -- Monetization safety: TikTok Creator Rewards + YouTube Shorts Content ID.
  -- false = safe to use beyond 60s; true = must cap runtime at ≤60s or claim risk.
  is_copyright_restricted BOOLEAN NOT NULL DEFAULT TRUE,
  is_copyright_safe_for_monetization BOOLEAN NOT NULL DEFAULT FALSE,
  fetched_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (platform, sound_id)
);

CREATE INDEX IF NOT EXISTS idx_shared_trending_audio_platform_rank
  ON shared_trending_audio (platform, rank);
CREATE INDEX IF NOT EXISTS idx_shared_trending_audio_fetched
  ON shared_trending_audio (fetched_at DESC);
CREATE INDEX IF NOT EXISTS idx_shared_trending_audio_moods
  ON shared_trending_audio USING GIN (mood_tags);

COMMIT;
