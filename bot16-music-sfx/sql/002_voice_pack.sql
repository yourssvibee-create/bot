-- Bot 20 — Voice pack additions
-- Migration 002: licensing gate, packs, reddit posts, review, spend, allowlists

BEGIN;

CREATE TABLE IF NOT EXISTS bot16_track_listings (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  track_id      UUID NOT NULL,
  marketplace   TEXT NOT NULL CHECK (marketplace IN ('audiojungle','pond5','bandcamp','gumroad')),
  title         TEXT NOT NULL,
  description   TEXT NOT NULL,
  tags_jsonb    JSONB NOT NULL,
  external_url  TEXT,
  status        TEXT NOT NULL DEFAULT 'pending'
                  CHECK (status IN ('pending','live','archived','blocked')),
  created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (track_id, marketplace)
);

CREATE TABLE IF NOT EXISTS bot16_packs (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  title         TEXT NOT NULL,
  mood          TEXT NOT NULL,
  use_case      TEXT NOT NULL,
  track_ids_jsonb JSONB NOT NULL,
  cover_path    TEXT,
  gumroad_url   TEXT,
  gumroad_product_id TEXT,
  price_cents   INT NOT NULL DEFAULT 1900,
  sales_count   INT NOT NULL DEFAULT 0,
  status        TEXT NOT NULL DEFAULT 'draft'
                  CHECK (status IN ('draft','live','archived')),
  created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_bot16_packs_status ON bot16_packs (status, sales_count DESC);

CREATE TABLE IF NOT EXISTS bot16_subreddit_posts (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  subreddit   TEXT NOT NULL,
  pack_id     UUID REFERENCES bot16_packs(id) ON DELETE SET NULL,
  post_url    TEXT,
  posted_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_bot16_subreddit_recent ON bot16_subreddit_posts (subreddit, posted_at DESC);

CREATE TABLE IF NOT EXISTS bot16_bot2_crossposts (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  pack_id     UUID NOT NULL REFERENCES bot16_packs(id) ON DELETE CASCADE,
  platform    TEXT NOT NULL CHECK (platform IN ('x','linkedin')),
  posted_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_bot16_crosspost_month ON bot16_bot2_crossposts (posted_at);

CREATE TABLE IF NOT EXISTS bot16_review_queue (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  track_id      UUID NOT NULL,
  kind          TEXT NOT NULL,
  payload       JSONB,
  reason        TEXT,
  status        TEXT NOT NULL DEFAULT 'pending'
                  CHECK (status IN ('pending','approved','rejected','expired')),
  created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  decided_at    TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS bot16_spend_log (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  op_kind       TEXT NOT NULL,
  cents         INT  NOT NULL,
  ref_id        UUID,
  spent_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_bot16_spend_day ON bot16_spend_log (spent_at);

CREATE TABLE IF NOT EXISTS bot16_use_case_allowlist (
  use_case    TEXT PRIMARY KEY,
  notes       TEXT
);
CREATE TABLE IF NOT EXISTS bot16_mood_tag_allowlist (
  mood        TEXT PRIMARY KEY,
  notes       TEXT
);

INSERT INTO bot16_use_case_allowlist (use_case) VALUES
  ('corporate background'), ('product demo'), ('startup pitch'),
  ('cinematic trailer'), ('podcast intro'), ('vlog upbeat'),
  ('ad reel'), ('tutorial'), ('gaming loop'), ('ambient focus')
ON CONFLICT DO NOTHING;

INSERT INTO bot16_mood_tag_allowlist (mood) VALUES
  ('uplifting'), ('tense'), ('cinematic'), ('corporate'), ('chill'),
  ('energetic'), ('dark'), ('hopeful'), ('dramatic'), ('ambient')
ON CONFLICT DO NOTHING;

COMMIT;
