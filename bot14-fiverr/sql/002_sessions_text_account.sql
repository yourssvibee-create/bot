-- Fix: bot14_sessions.account_id was UUID FK to bot14_accounts (wrong — that
-- table is for social-distribution channels only). Session store uses free
-- text labels like 'fiverr_pro_buzzbuilder'. Convert to TEXT.
ALTER TABLE bot14_sessions DROP CONSTRAINT IF EXISTS bot14_sessions_account_id_fkey;
ALTER TABLE bot14_sessions ALTER COLUMN account_id TYPE TEXT USING account_id::text;
ALTER TABLE bot14_sessions ALTER COLUMN account_id SET NOT NULL;
CREATE INDEX IF NOT EXISTS idx_bot14_sessions_account ON bot14_sessions(account_id, last_validated_at DESC);
