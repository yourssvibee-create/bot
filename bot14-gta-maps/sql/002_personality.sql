-- Bot 18 — migration 002: personality column on bot14_maps.
--
-- Personality presets drive checkpoint/prop/vehicle choices and are picked
-- weighted-random at generate time. Storing the name lets us A/B shoutouts
-- and tune the weights after the first week.

BEGIN;

ALTER TABLE bot14_maps
  ADD COLUMN IF NOT EXISTS personality TEXT;

CREATE INDEX IF NOT EXISTS ix_bot14_maps_personality
  ON bot14_maps (personality, generated_at DESC);

COMMIT;
