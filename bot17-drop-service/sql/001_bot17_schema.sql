-- Bot 17 — Drop Servicing Factory schema (Video Editing + AI UGC).
-- Apply once against the Bot 7 Supabase project.
--
-- Table prefix: bot17_
-- Design: every row is one record in a flow stage; no cross-bot FKs.

BEGIN;

-- ─── Prospects (YouTubers + DTC brands scraped before outreach) ──────
CREATE TABLE IF NOT EXISTS bot17_prospects (
    id              BIGSERIAL PRIMARY KEY,
    source          TEXT NOT NULL,                  -- apollo | youtube | firecrawl | manual
    handle          TEXT NOT NULL,                  -- channel url or domain
    platform        TEXT NOT NULL,                  -- youtube | shopify | linkedin | etc.
    niche           TEXT,
    email           TEXT,
    display_name    TEXT,
    last_activity   TIMESTAMPTZ,
    score           INT DEFAULT 0,                  -- 0-100 from scorer.py
    score_json      JSONB,                          -- 5-axis breakdown
    enriched_at     TIMESTAMPTZ,
    status          TEXT NOT NULL DEFAULT 'queued', -- queued | contacted | replied | won | lost | skipped
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_bot17_prospects_status ON bot17_prospects(status);
CREATE INDEX IF NOT EXISTS ix_bot17_prospects_score  ON bot17_prospects(score DESC);
CREATE UNIQUE INDEX IF NOT EXISTS uq_bot17_prospects_handle ON bot17_prospects(platform, handle);

-- ─── Outreach touches (one row per sent touch) ───────────────────────
CREATE TABLE IF NOT EXISTS bot17_outreach (
    id                   BIGSERIAL PRIMARY KEY,
    prospect_id          BIGINT NOT NULL REFERENCES bot17_prospects(id) ON DELETE CASCADE,
    touch_number         INT NOT NULL CHECK (touch_number BETWEEN 1 AND 3),
    channel              TEXT NOT NULL,              -- email | linkedin_dm
    template_id          TEXT NOT NULL,
    subject              TEXT,
    body                 TEXT,
    simhash              BIGINT,                     -- for 60-day Hamming dedupe
    sent_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    reply_classification TEXT                        -- interested | not_now | stop | other
);
CREATE INDEX IF NOT EXISTS ix_bot17_outreach_prospect ON bot17_outreach(prospect_id);
CREATE INDEX IF NOT EXISTS ix_bot17_outreach_simhash  ON bot17_outreach(simhash);

-- ─── Orders (Stripe payment success) ─────────────────────────────────
CREATE TABLE IF NOT EXISTS bot17_orders (
    id                   BIGSERIAL PRIMARY KEY,
    stripe_payment_id    TEXT NOT NULL UNIQUE,       -- pi_* / cs_*
    stripe_customer_id   TEXT,
    client_email         TEXT NOT NULL,
    service              TEXT NOT NULL,              -- video_editing | ugc
    tier                 TEXT NOT NULL,              -- starter | retainer
    amount_cents         INT NOT NULL,
    currency             TEXT NOT NULL DEFAULT 'usd',
    status               TEXT NOT NULL DEFAULT 'new',-- new | briefed | assigned | in_qa | delivered | revised | closed | disputed
    telegram_card_id     BIGINT,                     -- Telegram message id of approval card
    approved_at          TIMESTAMPTZ,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_bot17_orders_status ON bot17_orders(status);
CREATE INDEX IF NOT EXISTS ix_bot17_orders_email  ON bot17_orders(client_email);

-- ─── Briefs (per order, after onboarding form submitted) ─────────────
CREATE TABLE IF NOT EXISTS bot17_briefs (
    id                    BIGSERIAL PRIMARY KEY,
    order_id              BIGINT NOT NULL UNIQUE REFERENCES bot17_orders(id) ON DELETE CASCADE,
    brand_context         TEXT,
    raw_assets_drive_link TEXT,
    style_refs            TEXT,
    generated_brief_text  TEXT,
    generated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─── Freelancer bench (vetted hires only — allowlist) ────────────────
CREATE TABLE IF NOT EXISTS bot17_freelancer_bench (
    id                BIGSERIAL PRIMARY KEY,
    name              TEXT NOT NULL,
    upwork_handle     TEXT NOT NULL UNIQUE,
    role              TEXT NOT NULL,                 -- video_editor_long | video_editor_short | ugc_specialist | qa_reviewer | scriptwriter
    rate_card         JSONB,                         -- {"per_video": 50, "per_retainer": 500, ...}
    pass_rate         NUMERIC(5,2) DEFAULT 100.00,   -- rolling 10-order %
    avg_turnaround_h  NUMERIC(6,2),
    active_orders     INT NOT NULL DEFAULT 0,
    total_earnings    INT NOT NULL DEFAULT 0,        -- in cents
    payout_method     TEXT NOT NULL,                 -- wise | payoneer
    payout_id         TEXT NOT NULL,
    status            TEXT NOT NULL DEFAULT 'available', -- available | busy | paused | removed
    last_assigned_at  TIMESTAMPTZ,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_bot17_bench_role_status ON bot17_freelancer_bench(role, status, pass_rate DESC);

-- ─── Assignments (one order → one assignment at a time) ──────────────
CREATE TABLE IF NOT EXISTS bot17_assignments (
    id             BIGSERIAL PRIMARY KEY,
    order_id       BIGINT NOT NULL REFERENCES bot17_orders(id) ON DELETE CASCADE,
    freelancer_id  BIGINT NOT NULL REFERENCES bot17_freelancer_bench(id),
    assigned_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    accepted_at    TIMESTAMPTZ,
    declined_at    TIMESTAMPTZ,
    deadline       TIMESTAMPTZ NOT NULL,
    delivered_at   TIMESTAMPTZ,
    status         TEXT NOT NULL DEFAULT 'pending',   -- pending | accepted | declined | delivered | rejected | reassigned
    drive_folder   TEXT                               -- shared Google Drive link
);
CREATE INDEX IF NOT EXISTS ix_bot17_assignments_order  ON bot17_assignments(order_id);
CREATE INDEX IF NOT EXISTS ix_bot17_assignments_status ON bot17_assignments(status);

-- ─── QA results (Groq pass + optional human review) ──────────────────
CREATE TABLE IF NOT EXISTS bot17_qa_results (
    id                 BIGSERIAL PRIMARY KEY,
    assignment_id      BIGINT NOT NULL UNIQUE REFERENCES bot17_assignments(id) ON DELETE CASCADE,
    groq_confidence    INT NOT NULL,                  -- 0-100
    groq_notes         TEXT,
    auto_passed        BOOLEAN NOT NULL DEFAULT FALSE,
    human_reviewed_at  TIMESTAMPTZ,
    human_decision     TEXT,                          -- pass | fail
    revision_notes     TEXT,
    created_at         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─── Deliveries (handoff to client + revision cycle) ─────────────────
CREATE TABLE IF NOT EXISTS bot17_deliveries (
    id                 BIGSERIAL PRIMARY KEY,
    assignment_id      BIGINT NOT NULL UNIQUE REFERENCES bot17_assignments(id) ON DELETE CASCADE,
    client_drive_link  TEXT,
    client_notified_at TIMESTAMPTZ,
    client_response    TEXT,                          -- approved | revision_requested | silent_approve
    revision_count     INT NOT NULL DEFAULT 0,
    closed_at          TIMESTAMPTZ
);

-- ─── Payouts (7-day hold after close) ────────────────────────────────
CREATE TABLE IF NOT EXISTS bot17_payouts (
    id             BIGSERIAL PRIMARY KEY,
    assignment_id  BIGINT NOT NULL UNIQUE REFERENCES bot17_assignments(id) ON DELETE CASCADE,
    freelancer_id  BIGINT NOT NULL REFERENCES bot17_freelancer_bench(id),
    amount_cents   INT NOT NULL,
    hold_until     TIMESTAMPTZ NOT NULL,
    transferred_at TIMESTAMPTZ,
    transfer_ref   TEXT,
    status         TEXT NOT NULL DEFAULT 'held',      -- held | ready | batched | transferred | failed
    created_at     TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_bot17_payouts_status ON bot17_payouts(status);

-- ─── Disputes (chargebacks + refund claims) ──────────────────────────
CREATE TABLE IF NOT EXISTS bot17_disputes (
    id             BIGSERIAL PRIMARY KEY,
    order_id       BIGINT NOT NULL REFERENCES bot17_orders(id) ON DELETE CASCADE,
    type           TEXT NOT NULL,                     -- chargeback | refund_claim | quality_complaint
    opened_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    resolution     TEXT,                              -- refunded | won | partial | pending
    refund_amount  INT NOT NULL DEFAULT 0
);

-- ─── Review queue (ambiguous QA + dispute escalation) ────────────────
CREATE TABLE IF NOT EXISTS bot17_review_queue (
    id              BIGSERIAL PRIMARY KEY,
    item_type       TEXT NOT NULL,                    -- qa | dispute | reassignment
    item_id         BIGINT NOT NULL,
    groq_confidence INT,
    context_json    JSONB,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    resolved_at     TIMESTAMPTZ,
    admin_decision  TEXT
);
CREATE INDEX IF NOT EXISTS ix_bot17_review_queue_open ON bot17_review_queue(resolved_at) WHERE resolved_at IS NULL;

-- ─── Suppressions (opt-out blocklist shared across outbound bots) ────
-- NOTE: canonical table lives at public.outreach_suppressions (shared).
-- This view is a bot-scoped read alias; writes go to the shared table.
CREATE OR REPLACE VIEW bot17_suppressions AS
    SELECT email AS prospect_email,
           suppressed_at,
           reason
      FROM public.outreach_suppressions
     WHERE source IN ('bot17', 'global');

COMMIT;
