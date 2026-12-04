-- Perceptual-hash store for near-duplicate dedup of rendered Flux images.
-- See src/safety/phash_dedup.py.

CREATE TABLE IF NOT EXISTS bot17_image_hashes (
    image_id    BIGINT PRIMARY KEY,
    phash       TEXT NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS bot17_image_hashes_created_at_idx
    ON bot17_image_hashes (created_at DESC);
