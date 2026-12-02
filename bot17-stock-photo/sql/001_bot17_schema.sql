-- Bot 17 — Stock Photo / AI Art schema.
-- Apply once against Supabase. All tables RLS-off (service-role only).

CREATE TABLE IF NOT EXISTS bot17_concepts (
    id              BIGSERIAL PRIMARY KEY,
    slug            TEXT UNIQUE NOT NULL,
    title           TEXT NOT NULL,
    category        TEXT NOT NULL,                -- business | lifestyle | isolated | abstract | concept
    seed_keywords   TEXT[] NOT NULL DEFAULT '{}',
    source          TEXT NOT NULL,                -- shutterstock | adobe | pinterest_trends | getty | manual
    demand_score    NUMERIC(5,2),                 -- 0–100
    saturation      NUMERIC(5,2),                 -- 0–100 (lower = better)
    safety_score    NUMERIC(5,2),                 -- 0–100 (higher = safer for commercial)
    lucrative_score NUMERIC(5,2),                 -- 0–100
    flux_fit_score  NUMERIC(5,2),                 -- 0–100 (penalises portrait-reliant concepts)
    total_score     NUMERIC(6,2),                 -- weighted composite
    simhash         BIGINT,
    status          TEXT NOT NULL DEFAULT 'queued',  -- queued | approved | rejected | used
    rejected_reason TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    used_at         TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS idx_bot17_concepts_status   ON bot17_concepts(status);
CREATE INDEX IF NOT EXISTS idx_bot17_concepts_category ON bot17_concepts(category);
CREATE INDEX IF NOT EXISTS idx_bot17_concepts_simhash  ON bot17_concepts(simhash);

CREATE TABLE IF NOT EXISTS bot17_images (
    id              BIGSERIAL PRIMARY KEY,
    concept_id      BIGINT REFERENCES bot17_concepts(id) ON DELETE CASCADE,
    category        TEXT NOT NULL,
    angle           TEXT NOT NULL,                -- hero | wide | flatlay | conceptual
    palette         TEXT NOT NULL,                -- short palette slug
    prompt          TEXT NOT NULL,
    negative_prompt TEXT,
    seed            BIGINT,
    width_px        INT,
    height_px       INT,
    asset_path      TEXT NOT NULL,                -- local path or object-store key
    thumb_path      TEXT,
    perceptual_hash BIGINT,                       -- for dedup
    safety_passed   BOOLEAN NOT NULL DEFAULT false,
    safety_notes    TEXT,
    title           TEXT,                         -- ≤100 chars
    keywords        TEXT[] NOT NULL DEFAULT '{}', -- 25–50
    status          TEXT NOT NULL DEFAULT 'rendered',  -- rendered | upscaled | safe | metadata | approved | rejected | uploaded
    approval_msg_id BIGINT,
    approved_at     TIMESTAMPTZ,
    approved_by     TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_bot17_images_status   ON bot17_images(status);
CREATE INDEX IF NOT EXISTS idx_bot17_images_concept  ON bot17_images(concept_id);
CREATE INDEX IF NOT EXISTS idx_bot17_images_phash    ON bot17_images(perceptual_hash);

CREATE TABLE IF NOT EXISTS bot17_uploads (
    id              BIGSERIAL PRIMARY KEY,
    image_id        BIGINT NOT NULL REFERENCES bot17_images(id) ON DELETE CASCADE,
    platform        TEXT NOT NULL,                -- adobe | shutterstock | freepik | pond5
    marketplace_id  TEXT,                         -- platform-side asset id after accept
    platform_url    TEXT,
    status          TEXT NOT NULL DEFAULT 'pending',  -- pending | uploaded | accepted | rejected | failed
    error           TEXT,
    dispatched_at   TIMESTAMPTZ,
    accepted_at     TIMESTAMPTZ,
    UNIQUE (image_id, platform)
);
CREATE INDEX IF NOT EXISTS idx_bot17_uploads_status   ON bot17_uploads(status);
CREATE INDEX IF NOT EXISTS idx_bot17_uploads_platform ON bot17_uploads(platform);

CREATE TABLE IF NOT EXISTS bot17_sales (
    id              BIGSERIAL PRIMARY KEY,
    upload_id       BIGINT REFERENCES bot17_uploads(id) ON DELETE SET NULL,
    image_id        BIGINT REFERENCES bot17_images(id) ON DELETE SET NULL,
    platform        TEXT NOT NULL,
    marketplace_id  TEXT,
    license_type    TEXT,                         -- standard | extended | subscription
    royalty_usd     NUMERIC(10,4) NOT NULL,
    sold_at         TIMESTAMPTZ NOT NULL,
    raw             JSONB,
    inserted_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (platform, marketplace_id, sold_at, royalty_usd)
);
CREATE INDEX IF NOT EXISTS idx_bot17_sales_platform ON bot17_sales(platform);
CREATE INDEX IF NOT EXISTS idx_bot17_sales_sold_at  ON bot17_sales(sold_at);

CREATE TABLE IF NOT EXISTS bot17_rejected (
    id          BIGSERIAL PRIMARY KEY,
    ref_kind    TEXT NOT NULL,                    -- concept | image | upload
    ref_id      BIGINT NOT NULL,
    reason      TEXT NOT NULL,                    -- human_tap | safety_regex | safety_vision | trademark | low_score | platform_qa | dedup
    payload     JSONB,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_bot17_rejected_ref ON bot17_rejected(ref_kind, ref_id);

-- Per-platform daily upload counter view (used by rate_limiter).
CREATE OR REPLACE VIEW bot17_uploads_today AS
SELECT platform, COUNT(*) AS n
FROM bot17_uploads
WHERE dispatched_at::date = (now() AT TIME ZONE 'UTC')::date
GROUP BY platform;
