-- Bot 18 — Voice pack additions
-- Migration 002: 3-touch sequence, personality assignment, viral, review, spend

BEGIN;

CREATE TABLE IF NOT EXISTS bot14_personality_assignment_log (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  creator_id      UUID NOT NULL REFERENCES bot14_creators(id) ON DELETE CASCADE,
  map_id          UUID NOT NULL REFERENCES bot14_maps(id)     ON DELETE CASCADE,
  personality     TEXT NOT NULL
                    CHECK (personality IN ('face_to_face','troll','chase','height_climb')),
  competitor_bucket TEXT,
  assigned_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (creator_id, map_id)
);
CREATE INDEX IF NOT EXISTS ix_bot14_pa_bucket ON bot14_personality_assignment_log (competitor_bucket, personality);

CREATE TABLE IF NOT EXISTS bot14_pitch_touches (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  creator_id    UUID NOT NULL REFERENCES bot14_creators(id) ON DELETE CASCADE,
  map_id        UUID NOT NULL REFERENCES bot14_maps(id)     ON DELETE CASCADE,
  touch_no      INT  NOT NULL CHECK (touch_no IN (1,2,3)),
  channel       TEXT NOT NULL,
  sent_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  body_sha      TEXT,
  reference_used TEXT,
  UNIQUE (creator_id, map_id, touch_no)
);

CREATE TABLE IF NOT EXISTS bot14_subreddit_posts (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  subreddit   TEXT NOT NULL,
  map_id      UUID REFERENCES bot14_maps(id) ON DELETE SET NULL,
  post_url    TEXT,
  posted_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_bot14_subreddit_recent ON bot14_subreddit_posts (subreddit, posted_at DESC);

CREATE TABLE IF NOT EXISTS bot14_shoutouts (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  creator_id    UUID REFERENCES bot14_creators(id) ON DELETE SET NULL,
  map_id        UUID REFERENCES bot14_maps(id)     ON DELETE SET NULL,
  vod_url       TEXT,
  concurrent_viewers INT,
  clipped_url   TEXT,
  detected_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS bot14_angle_performance (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  personality   TEXT NOT NULL,
  region        TEXT,
  shoutouts     INT NOT NULL DEFAULT 0,
  downloads     INT NOT NULL DEFAULT 0,
  cold_at       TIMESTAMPTZ,
  updated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (personality, region)
);

CREATE TABLE IF NOT EXISTS bot14_review_queue (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  kind          TEXT NOT NULL,
  payload       JSONB NOT NULL,
  confidence    NUMERIC(4,3),
  status        TEXT NOT NULL DEFAULT 'pending'
                  CHECK (status IN ('pending','approved','rejected','expired')),
  created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  decided_at    TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS bot14_spend_log (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  op_kind       TEXT NOT NULL,
  cents         INT  NOT NULL,
  ref_id        UUID,
  spent_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_bot14_spend_day ON bot14_spend_log (spent_at);

-- Allowlists (judgment-call tables)
CREATE TABLE IF NOT EXISTS bot14_creator_allowlist (
  handle      TEXT PRIMARY KEY,
  platform    TEXT NOT NULL,
  notes       TEXT
);
CREATE TABLE IF NOT EXISTS bot14_subreddit_allowlist (
  subreddit   TEXT PRIMARY KEY,
  notes       TEXT
);

COMMIT;
