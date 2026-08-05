-- ============================================================
-- DAY 95 MIGRATION: GBP primary category
-- Created: Day 95 — Aug 5, 2026
-- Purpose: store the Google Business Profile primary category so
--          draft-reply can write industry-aware replies.
-- Apply via Supabase MCP.
-- ============================================================

ALTER TABLE public.businesses ADD COLUMN IF NOT EXISTS gbp_primary_category text;
