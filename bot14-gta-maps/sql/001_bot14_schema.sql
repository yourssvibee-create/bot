-- Bot 18 — GTA 5 Race Map Factory + Pitcher
-- Migration 001: initial schema (5 tables + indexes)

BEGIN;

CREATE TABLE IF NOT EXISTS bot14_maps (
  id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  title             TEXT NOT NULL,
  description       TEXT,
  race_type         TEXT NOT NULL
                       CHECK (race_type IN ('standard','stunt','gta_race','rally','arena')),
  region            TEXT NOT NULL,
  vehicle_class     TEXT NOT NULL,
  lap_count         INT  NOT NULL DEFAULT 1,
  time_of_day       TEXT,
  weather           TEXT,
  checkpoint_count  INT,
  json_path         TEXT,
  preview_path      TEXT,
  playtest_pred     JSONB,
  validator_notes   TEXT,
  rsc_url           TEXT,
  status            TEXT NOT NULL DEFAULT 'generated'
                       CHECK (status IN ('generated','approved','rejected','uploaded','failed')),
  generated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  approved_at       TIMESTAMPTZ,
  uploaded_at       TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS ix_bot14_maps_status ON bot14_maps (status, generated_at DESC);
CREATE INDEX IF NOT EXISTS ix_bot14_maps_type ON bot14_maps (race_type);

CREATE TABLE IF NOT EXISTS bot14_creators (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  platform        TEXT NOT NULL CHECK (platform IN ('youtube','twitch','x')),
  external_id     TEXT NOT NULL,
  handle          TEXT NOT NULL,
  display_name    TEXT,
  followers       INT NOT NULL DEFAULT 0,
  avg_viewers     NUMERIC(10,2),
  gta_relevance   NUMERIC(4,2),
  contact_email   TEXT,
  last_pitched_at TIMESTAMPTZ,
  status          TEXT NOT NULL DEFAULT 'new'
                    CHECK (status IN ('new','ready','pitched','replied','shouted_out','opted_out')),
  UNIQUE (platform, external_id)
);
CREATE INDEX IF NOT EXISTS ix_bot14_creators_status ON bot14_creators (status, gta_relevance DESC);

CREATE TABLE IF NOT EXISTS bot14_pitches (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  creator_id    UUID NOT NULL REFERENCES bot14_creators(id) ON DELETE CASCADE,
  map_id        UUID NOT NULL REFERENCES bot14_maps(id) ON DELETE CASCADE,
  channel       TEXT NOT NULL CHECK (channel IN ('email','youtube_dm','twitch_dm','x_dm')),
  sent_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  replied_at    TIMESTAMPTZ,
  shouted_out_url TEXT,
  UNIQUE (creator_id, map_id, channel)
);

CREATE TABLE IF NOT EXISTS bot14_packs (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  title         TEXT NOT NULL,
  description   TEXT,
  map_ids_jsonb JSONB NOT NULL,
  gumroad_product_id TEXT,
  gumroad_url   TEXT,
  price_cents   INT NOT NULL DEFAULT 999,
  status        TEXT NOT NULL DEFAULT 'draft'
                  CHECK (status IN ('draft','live','archived')),
  built_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS bot14_pack_sales (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  pack_id       UUID NOT NULL REFERENCES bot14_packs(id) ON DELETE CASCADE,
  day           DATE NOT NULL,
  sales         INT NOT NULL DEFAULT 0,
  gross_cents   BIGINT NOT NULL DEFAULT 0,
  UNIQUE (pack_id, day)
);

COMMIT;
