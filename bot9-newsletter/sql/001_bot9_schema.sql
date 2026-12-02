-- Bot 9 — Newsletter + Backlink Farm schema.
-- Apply once against Supabase. All tables RLS-off (service-role only).

CREATE TABLE IF NOT EXISTS bot9_topics (
    id              BIGSERIAL PRIMARY KEY,
    slug            TEXT UNIQUE NOT NULL,
    title           TEXT NOT NULL,
    angle           TEXT NOT NULL,              -- SMB-SEO / review-strategy / birdeye-alt / local-seo / case-study
    seo_keyword     TEXT NOT NULL,
    simhash         BIGINT,                     -- 64-bit SimHash for dedup
    trend_score     NUMERIC(5,2),               -- Google Trends 0-100
    status          TEXT NOT NULL DEFAULT 'queued',  -- queued | approved | rejected | used
    source          TEXT,                       -- trends | firecrawl | manual
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    used_at         TIMESTAMPTZ,
    rejected_reason TEXT
);
CREATE INDEX IF NOT EXISTS idx_bot9_topics_status  ON bot9_topics(status);
CREATE INDEX IF NOT EXISTS idx_bot9_topics_simhash ON bot9_topics(simhash);

CREATE TABLE IF NOT EXISTS bot9_editions (
    id                  BIGSERIAL PRIMARY KEY,
    topic_id            BIGINT REFERENCES bot9_topics(id),
    slug                TEXT UNIQUE NOT NULL,            -- used in canonical URL
    title               TEXT NOT NULL,
    body_md             TEXT NOT NULL,
    featured_image_url  TEXT,
    inline_assets       JSONB NOT NULL DEFAULT '[]'::jsonb,
    beehiiv_post_id     TEXT,
    beehiiv_url         TEXT,
    blog_commit_sha     TEXT,
    blog_url            TEXT,
    approval_msg_id     BIGINT,                          -- Telegram message id of approval card
    approved_at         TIMESTAMPTZ,
    approved_by         TEXT,
    publish_live        BOOLEAN NOT NULL DEFAULT false,  -- captured at approval time
    status              TEXT NOT NULL DEFAULT 'draft',   -- draft | awaiting_tap | approved | published | failed
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_bot9_editions_status ON bot9_editions(status);

CREATE TABLE IF NOT EXISTS bot9_republishes (
    id              BIGSERIAL PRIMARY KEY,
    edition_id      BIGINT NOT NULL REFERENCES bot9_editions(id) ON DELETE CASCADE,
    platform        TEXT NOT NULL,     -- medium | wordpress | blogger | devto | hashnode | notion | tumblr | mirror | linkedin_articles | substack
    platform_url    TEXT,
    platform_post_id TEXT,
    canonical_set   BOOLEAN NOT NULL DEFAULT false,   -- enforcer verified rel=canonical pointed at ominvo.com/<slug>
    bio_included    BOOLEAN NOT NULL DEFAULT false,
    inline_link_count INT NOT NULL DEFAULT 0,
    status          TEXT NOT NULL DEFAULT 'pending',  -- pending | published | failed | skipped
    error           TEXT,
    dispatched_at   TIMESTAMPTZ,
    published_at    TIMESTAMPTZ,
    UNIQUE (edition_id, platform)
);
CREATE INDEX IF NOT EXISTS idx_bot9_republishes_status ON bot9_republishes(status);

CREATE TABLE IF NOT EXISTS bot9_backlinks (
    id              BIGSERIAL PRIMARY KEY,
    edition_id      BIGINT REFERENCES bot9_editions(id) ON DELETE CASCADE,
    platform        TEXT NOT NULL,
    backlink_url    TEXT NOT NULL,
    target_url      TEXT NOT NULL,                    -- the ominvo.com/<slug> they link to
    is_live         BOOLEAN NOT NULL DEFAULT false,
    is_canonical    BOOLEAN NOT NULL DEFAULT false,
    last_checked_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    first_seen_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (edition_id, platform, backlink_url)
);

CREATE TABLE IF NOT EXISTS bot9_rejected (
    id          BIGSERIAL PRIMARY KEY,
    ref_kind    TEXT NOT NULL,    -- topic | edition | publish
    ref_id      BIGINT NOT NULL,
    reason      TEXT NOT NULL,
    payload     JSONB,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
