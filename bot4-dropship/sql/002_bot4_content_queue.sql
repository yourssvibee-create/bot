-- Bot 4 — migration 002: bot4_content_queue
--
-- Bot 4 generates content (hooks + captions) and writes rows here. Bot 2
-- reads this queue and dispatches via its existing @shopominvo adapters.
-- Separate from bot2_content_queue so account routing (@shopominvo vs
-- @omin_vo) stays clean and the two brands never cross-post.

BEGIN;

CREATE TABLE IF NOT EXISTS bot4_content_queue (
  id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  product_id        UUID NOT NULL REFERENCES bot4_products(id) ON DELETE CASCADE,
  platform          TEXT NOT NULL
                       CHECK (platform IN (
                         'tiktok', 'instagram', 'youtube_shorts', 'pinterest',
                         'reddit', 'facebook_marketplace', 'x', 'threads'
                       )),
  -- Which @shopominvo account family Bot 2 should use. Opaque to Bot 4;
  -- Bot 2 maps this to a concrete session handle.
  handle_family     TEXT NOT NULL DEFAULT 'shopominvo',
  hook_family       TEXT NOT NULL
                       CHECK (hook_family IN (
                         'pain_visible', 'outcome_tease', 'curiosity_gap',
                         'controversy', 'visual_break', 'question'
                       )),
  body              TEXT NOT NULL,
  -- 'flagged' → anti_pillar shop_mode found issues; approval card picks up.
  -- 'queued'  → ready for Bot 2 to dispatch.
  -- 'dispatched' / 'failed' → set by Bot 2's consumer.
  status            TEXT NOT NULL DEFAULT 'queued'
                       CHECK (status IN ('queued', 'flagged', 'dispatched', 'failed', 'killed')),
  findings_jsonb    JSONB NOT NULL DEFAULT '[]'::jsonb,
  launch_day        INT NOT NULL DEFAULT 1,
  scheduled_at      TIMESTAMPTZ,
  dispatched_at     TIMESTAMPTZ,
  external_post_id  TEXT,
  created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_bot4_content_queue_status
  ON bot4_content_queue (status, scheduled_at);

CREATE INDEX IF NOT EXISTS ix_bot4_content_queue_product
  ON bot4_content_queue (product_id, platform, hook_family);

COMMIT;
