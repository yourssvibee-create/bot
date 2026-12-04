-- Bot 20 — AI Music & SFX Pack Factory
-- Migration 001: initial schema (6 tables + indexes)

BEGIN;

CREATE TABLE IF NOT EXISTS bot16_concepts (
  id             UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  title          TEXT NOT NULL,
  bpm_target     INT,
  genre          TEXT,
  mood           TEXT,
  source         TEXT CHECK (source IN ('audiojungle_trending','pond5_trending','pinterest_trending','seed')),
  demand_score   NUMERIC(5,2),
  saturation     NUMERIC(5,2),
  marketability  NUMERIC(5,2),
  total_score    NUMERIC(5,2),
  status         TEXT NOT NULL DEFAULT 'new'
                   CHECK (status IN ('new','scored','queued','generated','rejected')),
  scraped_at     TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_bot16_concepts_status ON bot16_concepts (status, total_score DESC NULLS LAST);

CREATE TABLE IF NOT EXISTS bot16_tracks (
  id             UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  concept_id     UUID REFERENCES bot16_concepts(id) ON DELETE SET NULL,
  title          TEXT NOT NULL,
  generator      TEXT NOT NULL CHECK (generator IN ('suno','stable_audio','edge_tts','xtts')),
  prompt         TEXT,
  audio_path     TEXT,
  waveform_path  TEXT,
  duration_s     NUMERIC(8,2),
  bpm            INT,
  key_signature  TEXT,
  tags_jsonb     JSONB,
  description    TEXT,
  qa_passed      BOOLEAN NOT NULL DEFAULT FALSE,
  qa_notes       TEXT,
  status         TEXT NOT NULL DEFAULT 'pending'
                   CHECK (status IN ('pending','approved','rejected','uploaded')),
  generated_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  approved_at    TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS ix_bot16_tracks_status ON bot16_tracks (status, approved_at);

CREATE TABLE IF NOT EXISTS bot16_packs (
  id             UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  title          TEXT NOT NULL,
  description    TEXT,
  cover_url      TEXT,
  bundle_price_cents INT NOT NULL DEFAULT 1900,
  tracks_jsonb   JSONB NOT NULL,
  built_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  status         TEXT NOT NULL DEFAULT 'draft'
                   CHECK (status IN ('draft','published','archived'))
);

CREATE TABLE IF NOT EXISTS bot16_uploads (
  id             UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  track_id       UUID REFERENCES bot16_tracks(id) ON DELETE CASCADE,
  pack_id        UUID REFERENCES bot16_packs(id)  ON DELETE CASCADE,
  marketplace    TEXT NOT NULL CHECK (marketplace IN ('audiojungle','pond5','bandcamp','gumroad')),
  external_id    TEXT,
  external_url   TEXT,
  status         TEXT NOT NULL DEFAULT 'pending'
                   CHECK (status IN ('pending','live','rejected','removed')),
  uploaded_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  last_polled_at TIMESTAMPTZ,
  CHECK (track_id IS NOT NULL OR pack_id IS NOT NULL)
);
CREATE INDEX IF NOT EXISTS ix_bot16_uploads_mkt_status ON bot16_uploads (marketplace, status);

CREATE TABLE IF NOT EXISTS bot16_royalties (
  id             UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  upload_id      UUID NOT NULL REFERENCES bot16_uploads(id) ON DELETE CASCADE,
  day            DATE NOT NULL,
  sales          INT NOT NULL DEFAULT 0,
  gross_cents    BIGINT NOT NULL DEFAULT 0,
  net_cents      BIGINT NOT NULL DEFAULT 0,
  UNIQUE (upload_id, day)
);

CREATE TABLE IF NOT EXISTS bot16_promo_posts (
  id             UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  pack_id        UUID REFERENCES bot16_packs(id) ON DELETE CASCADE,
  platform       TEXT NOT NULL CHECK (platform IN ('pinterest','behance')),
  external_url   TEXT,
  posted_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  clicks         INT NOT NULL DEFAULT 0
);

COMMIT;
