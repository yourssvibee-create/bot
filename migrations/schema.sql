-- ============================================================================
-- OMINVO — COMPLETE SCHEMA (public)
-- Extracted from live Supabase project ehnctfsmqowfuahnwsor on Day 88, 30 Jul 2026.
-- Structure only. No data.
--
-- This file is the disaster-recovery baseline. Applied to an empty Supabase
-- project it reproduces the database. Apply in file order — sections depend on
-- earlier sections (SQL functions parse table refs at creation; policies call
-- current_user_business_id()).
--
-- NOTE: section 7's trigger lives on auth.users, NOT public. A dump taken with
-- pg_dump --schema=public would silently omit it and every future signup would
-- fail to create a profile. It is included here deliberately.
--
-- UPDATED Day 92, 1 Aug 2026: hand-reconstructed (not re-extracted from a live
-- connection — no DB access from this session) to add the 5 gbp_* location
-- columns on businesses, and the competitors / competitor_snapshots tables,
-- per the exact DDL applied to the live project earlier today. Everything
-- else in this file is unchanged from the Day 88 extraction and has NOT been
-- reverified against the live DB.
-- ============================================================================


-- ============================================================================
-- 1. EXTENSIONS
-- ============================================================================

CREATE EXTENSION IF NOT EXISTS pgcrypto WITH SCHEMA extensions;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp" WITH SCHEMA extensions;
CREATE EXTENSION IF NOT EXISTS pg_stat_statements WITH SCHEMA extensions;


-- ============================================================================
-- 2. TABLES
-- ============================================================================

CREATE TABLE public.users (
  id uuid NOT NULL,
  email text NOT NULL,
  business_name text,
  subscription_tier text DEFAULT 'noob'::text,
  billing_interval text DEFAULT 'monthly'::text,
  country_code text,
  currency text DEFAULT 'usd'::text,
  payment_gateway text,
  stripe_customer_id text,
  razorpay_customer_id text,
  subscription_status text DEFAULT 'inactive'::text,
  created_at timestamp with time zone DEFAULT now(),
  last_active_date timestamp with time zone DEFAULT now(),
  business_type text,
  email_alerts_enabled boolean DEFAULT true NOT NULL,
  email_alert_filter text DEFAULT 'all'::text NOT NULL,
  unsubscribe_reason text,
  email_digest_preference text DEFAULT 'instant'::text NOT NULL,
  email_digest_time text DEFAULT '20:00'::text NOT NULL,
  email_digest_day text DEFAULT 'monday'::text NOT NULL
);

CREATE TABLE public.businesses (
  id uuid DEFAULT gen_random_uuid() NOT NULL,
  name text NOT NULL,
  business_type text,
  subscription_tier text DEFAULT 'noob'::text NOT NULL,
  subscription_status text DEFAULT 'inactive'::text NOT NULL,
  stripe_customer_id text,
  place_id text,
  created_at timestamp with time zone DEFAULT now(),
  slug text,
  email_monthly_report boolean DEFAULT true NOT NULL,
  risk_level text DEFAULT 'green'::text NOT NULL,
  referral_code text NOT NULL,
  referred_by text,
  successful_referrals integer DEFAULT 0 NOT NULL,
  gbp_refresh_token text,
  gbp_account_name text,
  gbp_location_name text,
  gbp_connected_at timestamp with time zone,
  gbp_latitude double precision,
  gbp_longitude double precision,
  gbp_place_id text,
  gbp_maps_uri text,
  gbp_new_review_uri text,
  gbp_primary_category text
);

CREATE TABLE public.business_members (
  id uuid DEFAULT gen_random_uuid() NOT NULL,
  business_id uuid NOT NULL,
  user_id uuid NOT NULL,
  role text NOT NULL,
  invited_by uuid,
  joined_at timestamp with time zone DEFAULT now()
);

CREATE TABLE public.reviews (
  id uuid DEFAULT gen_random_uuid() NOT NULL,
  user_id uuid NOT NULL,
  platform text DEFAULT 'google'::text NOT NULL,
  reviewer_name text NOT NULL,
  reviewer_avatar_url text,
  rating integer NOT NULL,
  review_text text,
  review_date timestamp with time zone NOT NULL,
  is_replied boolean DEFAULT false NOT NULL,
  external_review_id text,
  raw_data jsonb,
  created_at timestamp with time zone DEFAULT now() NOT NULL,
  business_id uuid NOT NULL
);

CREATE TABLE public.ai_responses (
  id uuid DEFAULT gen_random_uuid() NOT NULL,
  user_id uuid NOT NULL,
  review_id uuid,
  draft_text text NOT NULL,
  posted_text text,
  status text DEFAULT 'draft'::text NOT NULL,
  tokens_used integer,
  created_at timestamp with time zone DEFAULT now() NOT NULL,
  posted_at timestamp with time zone,
  user_edited boolean DEFAULT false NOT NULL,
  edit_distance integer,
  business_id uuid NOT NULL
);

CREATE TABLE public.api_usage (
  id uuid DEFAULT gen_random_uuid() NOT NULL,
  business_id uuid NOT NULL,
  date text NOT NULL,
  hour_bucket integer DEFAULT 0 NOT NULL,
  hourly_count integer DEFAULT 0 NOT NULL,
  daily_count integer DEFAULT 0 NOT NULL,
  updated_at timestamp with time zone DEFAULT now() NOT NULL
);

CREATE TABLE public.ip_usage (
  ip_address text NOT NULL,
  date date NOT NULL,
  hour_bucket integer NOT NULL,
  hourly_count integer DEFAULT 0 NOT NULL,
  daily_count integer DEFAULT 0 NOT NULL,
  updated_at timestamp with time zone DEFAULT now() NOT NULL
);

CREATE TABLE public.tier_history (
  id uuid DEFAULT gen_random_uuid() NOT NULL,
  user_id uuid NOT NULL,
  from_tier text,
  to_tier text NOT NULL,
  changed_by text NOT NULL,
  created_at timestamp with time zone DEFAULT now() NOT NULL,
  business_id uuid NOT NULL
);

CREATE TABLE public.team_invites (
  id uuid DEFAULT gen_random_uuid() NOT NULL,
  business_id uuid NOT NULL,
  email text NOT NULL,
  token uuid DEFAULT gen_random_uuid() NOT NULL,
  invited_by uuid NOT NULL,
  role text DEFAULT 'member'::text NOT NULL,
  status text DEFAULT 'pending'::text NOT NULL,
  created_at timestamp with time zone DEFAULT now() NOT NULL,
  expires_at timestamp with time zone DEFAULT (now() + '1 day'::interval) NOT NULL
);

CREATE TABLE public.testimonials (
  id uuid DEFAULT gen_random_uuid() NOT NULL,
  business_id uuid NOT NULL,
  submitted_by_user_id uuid NOT NULL,
  full_name text NOT NULL,
  review_text text NOT NULL,
  business_type text NOT NULL,
  other_business_type text,
  status text DEFAULT 'approved'::text NOT NULL,
  created_at timestamp with time zone DEFAULT now() NOT NULL,
  moderated_at timestamp with time zone
);

CREATE TABLE public.waitlist (
  id uuid DEFAULT gen_random_uuid() NOT NULL,
  email text NOT NULL,
  created_at timestamp with time zone DEFAULT now() NOT NULL,
  name text,
  business_name text,
  business_type text,
  referral_source text,
  cohort text DEFAULT 'beta'::text NOT NULL,
  country text,
  country_other text,
  referral_code text,
  referred_by text
);

CREATE TABLE public.blocked_businesses (
  id uuid DEFAULT gen_random_uuid() NOT NULL,
  business_id uuid NOT NULL,
  reason text NOT NULL,
  blocked_at timestamp with time zone DEFAULT now() NOT NULL,
  blocked_by uuid,
  internal_notes text,
  lifted_at timestamp with time zone,
  lifted_reason text,
  lifted_by uuid,
  tier_at_block text
);

CREATE TABLE public.appeals (
  id uuid DEFAULT gen_random_uuid() NOT NULL,
  blocked_business_id uuid NOT NULL,
  token text NOT NULL,
  message text NOT NULL,
  status text DEFAULT 'pending'::text NOT NULL,
  submitted_at timestamp with time zone DEFAULT now() NOT NULL,
  decided_at timestamp with time zone,
  decided_by uuid,
  decision_note text
);

CREATE TABLE public.disputes (
  id uuid DEFAULT gen_random_uuid() NOT NULL,
  business_id uuid,
  stripe_dispute_id text NOT NULL,
  stripe_charge_id text,
  amount_cents integer NOT NULL,
  currency text DEFAULT 'usd'::text NOT NULL,
  reason text,
  status text NOT NULL,
  created_at timestamp with time zone DEFAULT now() NOT NULL
);

CREATE TABLE public.risk_signals (
  id uuid DEFAULT gen_random_uuid() NOT NULL,
  business_id uuid NOT NULL,
  signal_type text NOT NULL,
  severity text NOT NULL,
  payload jsonb DEFAULT '{}'::jsonb NOT NULL,
  created_at timestamp with time zone DEFAULT now() NOT NULL
);

CREATE TABLE public.signup_attempts (
  id uuid DEFAULT gen_random_uuid() NOT NULL,
  ip_address text NOT NULL,
  email text,
  user_agent text,
  attempted_at timestamp with time zone DEFAULT now() NOT NULL,
  outcome text NOT NULL,
  business_id uuid,
  reviewed boolean DEFAULT false NOT NULL,
  reviewed_at timestamp with time zone,
  reviewed_by uuid
);

CREATE TABLE public.ip_rate_limit_events (
  id uuid DEFAULT gen_random_uuid() NOT NULL,
  ip_address text NOT NULL,
  business_id uuid,
  attempted_at timestamp with time zone DEFAULT now() NOT NULL,
  limit_type text NOT NULL,
  reviewed boolean DEFAULT false NOT NULL,
  reviewed_at timestamp with time zone,
  reviewed_by uuid
);

CREATE TABLE public.service_health_log (
  id uuid DEFAULT gen_random_uuid() NOT NULL,
  service text NOT NULL,
  status text NOT NULL,
  response_time_ms integer,
  error_message text,
  checked_at timestamp with time zone DEFAULT now() NOT NULL
);

CREATE TABLE public.help_feedback (
  id uuid DEFAULT gen_random_uuid() NOT NULL,
  article_slug text NOT NULL,
  category text NOT NULL,
  helpful boolean NOT NULL,
  created_at timestamp with time zone DEFAULT now() NOT NULL
);

CREATE TABLE public.outreach_generations (
  id uuid DEFAULT gen_random_uuid() NOT NULL,
  created_at timestamp with time zone DEFAULT now() NOT NULL,
  business_name text NOT NULL,
  google_maps_url text,
  star_rating integer NOT NULL,
  reviewer_name text,
  review_text text NOT NULL,
  drafted_reply text NOT NULL,
  email_subject text NOT NULL,
  email_body text NOT NULL,
  admin_email text NOT NULL,
  sent_at timestamp with time zone
);

CREATE TABLE public.competitors (
  id uuid DEFAULT gen_random_uuid() NOT NULL,
  business_id uuid NOT NULL,
  place_id text NOT NULL,
  added_at timestamp with time zone DEFAULT now() NOT NULL,
  added_by uuid
);

CREATE TABLE public.competitor_snapshots (
  id uuid DEFAULT gen_random_uuid() NOT NULL,
  competitor_id uuid NOT NULL,
  business_id uuid NOT NULL,
  rating numeric(2,1),
  review_count integer,
  captured_at timestamp with time zone DEFAULT now() NOT NULL
);


-- ============================================================================
-- 3. PRIMARY KEYS, UNIQUE, CHECK CONSTRAINTS
-- ============================================================================

ALTER TABLE public.ai_responses ADD CONSTRAINT ai_responses_pkey PRIMARY KEY (id);
ALTER TABLE public.ai_responses ADD CONSTRAINT ai_responses_edit_distance_check CHECK (((edit_distance IS NULL) OR (edit_distance >= 0)));
ALTER TABLE public.ai_responses ADD CONSTRAINT ai_responses_status_check CHECK ((status = ANY (ARRAY['draft'::text, 'posted'::text, 'dismissed'::text])));

ALTER TABLE public.api_usage ADD CONSTRAINT api_usage_pkey PRIMARY KEY (id);
ALTER TABLE public.api_usage ADD CONSTRAINT api_usage_business_id_date_key UNIQUE (business_id, date);

ALTER TABLE public.appeals ADD CONSTRAINT appeals_pkey PRIMARY KEY (id);
ALTER TABLE public.appeals ADD CONSTRAINT appeals_token_key UNIQUE (token);
ALTER TABLE public.appeals ADD CONSTRAINT appeals_message_check CHECK ((char_length(message) <= 1000));
ALTER TABLE public.appeals ADD CONSTRAINT appeals_status_check CHECK ((status = ANY (ARRAY['pending'::text, 'approved'::text, 'denied'::text])));

ALTER TABLE public.blocked_businesses ADD CONSTRAINT blocked_businesses_pkey PRIMARY KEY (id);
ALTER TABLE public.blocked_businesses ADD CONSTRAINT blocked_businesses_business_id_key UNIQUE (business_id);
ALTER TABLE public.blocked_businesses ADD CONSTRAINT lifted_reason_valid CHECK (((lifted_reason = ANY (ARRAY['appeal_approved'::text, 'admin_unblock'::text])) OR (lifted_reason IS NULL)));

ALTER TABLE public.business_members ADD CONSTRAINT business_members_pkey PRIMARY KEY (id);
ALTER TABLE public.business_members ADD CONSTRAINT business_members_business_id_user_id_key UNIQUE (business_id, user_id);
ALTER TABLE public.business_members ADD CONSTRAINT business_members_role_check CHECK ((role = ANY (ARRAY['owner'::text, 'member'::text])));

ALTER TABLE public.businesses ADD CONSTRAINT businesses_pkey PRIMARY KEY (id);
ALTER TABLE public.businesses ADD CONSTRAINT businesses_referral_code_key UNIQUE (referral_code);
ALTER TABLE public.businesses ADD CONSTRAINT businesses_business_type_check CHECK ((business_type = ANY (ARRAY['salon'::text, 'restaurant'::text, 'gym'::text, 'dentist'::text, 'other'::text])));
ALTER TABLE public.businesses ADD CONSTRAINT businesses_risk_level_check CHECK ((risk_level = ANY (ARRAY['green'::text, 'yellow'::text, 'red'::text])));
ALTER TABLE public.businesses ADD CONSTRAINT businesses_slug_format CHECK (((slug IS NULL) OR ((slug ~ '^[a-z0-9-]+$'::text) AND ((length(slug) >= 3) AND (length(slug) <= 60)))));
ALTER TABLE public.businesses ADD CONSTRAINT businesses_subscription_tier_check CHECK ((subscription_tier = ANY (ARRAY['noob'::text, 'chad'::text, 'gigachad'::text, 'lifetime'::text])));

ALTER TABLE public.competitor_snapshots ADD CONSTRAINT competitor_snapshots_pkey PRIMARY KEY (id);

ALTER TABLE public.competitors ADD CONSTRAINT competitors_pkey PRIMARY KEY (id);
ALTER TABLE public.competitors ADD CONSTRAINT competitors_business_id_place_id_key UNIQUE (business_id, place_id);

ALTER TABLE public.disputes ADD CONSTRAINT disputes_pkey PRIMARY KEY (id);
ALTER TABLE public.disputes ADD CONSTRAINT disputes_stripe_dispute_id_key UNIQUE (stripe_dispute_id);

ALTER TABLE public.help_feedback ADD CONSTRAINT help_feedback_pkey PRIMARY KEY (id);

ALTER TABLE public.ip_rate_limit_events ADD CONSTRAINT ip_rate_limit_events_pkey PRIMARY KEY (id);
ALTER TABLE public.ip_rate_limit_events ADD CONSTRAINT ip_rate_limit_events_limit_type_check CHECK ((limit_type = ANY (ARRAY['hourly'::text, 'daily'::text])));

ALTER TABLE public.ip_usage ADD CONSTRAINT ip_usage_pkey PRIMARY KEY (ip_address, date);

ALTER TABLE public.outreach_generations ADD CONSTRAINT outreach_generations_pkey PRIMARY KEY (id);
ALTER TABLE public.outreach_generations ADD CONSTRAINT outreach_generations_star_rating_check CHECK (((star_rating >= 1) AND (star_rating <= 5)));

ALTER TABLE public.reviews ADD CONSTRAINT reviews_pkey PRIMARY KEY (id);
ALTER TABLE public.reviews ADD CONSTRAINT reviews_rating_check CHECK (((rating >= 1) AND (rating <= 5)));

ALTER TABLE public.risk_signals ADD CONSTRAINT risk_signals_pkey PRIMARY KEY (id);
ALTER TABLE public.risk_signals ADD CONSTRAINT risk_signals_severity_check CHECK ((severity = ANY (ARRAY['low'::text, 'medium'::text, 'high'::text])));
ALTER TABLE public.risk_signals ADD CONSTRAINT risk_signals_signal_type_check CHECK ((signal_type = ANY (ARRAY['chargeback'::text, 'spam_testimonial'::text, 'failed_payment'::text, 'manual_flag'::text, 'tos_violation'::text])));

ALTER TABLE public.service_health_log ADD CONSTRAINT service_health_log_pkey PRIMARY KEY (id);
ALTER TABLE public.service_health_log ADD CONSTRAINT service_health_log_service_check CHECK ((service = ANY (ARRAY['supabase'::text, 'stripe'::text, 'resend'::text, 'anthropic'::text])));
ALTER TABLE public.service_health_log ADD CONSTRAINT service_health_log_status_check CHECK ((status = ANY (ARRAY['ok'::text, 'degraded'::text, 'down'::text])));

ALTER TABLE public.signup_attempts ADD CONSTRAINT signup_attempts_pkey PRIMARY KEY (id);
ALTER TABLE public.signup_attempts ADD CONSTRAINT signup_attempts_outcome_check CHECK ((outcome = ANY (ARRAY['pending'::text, 'completed'::text, 'flag_dismissed'::text, 'flag_shown_abandoned'::text])));

ALTER TABLE public.team_invites ADD CONSTRAINT team_invites_pkey PRIMARY KEY (id);
ALTER TABLE public.team_invites ADD CONSTRAINT team_invites_token_key UNIQUE (token);
ALTER TABLE public.team_invites ADD CONSTRAINT team_invites_role_check CHECK ((role = 'member'::text));
ALTER TABLE public.team_invites ADD CONSTRAINT team_invites_status_check CHECK ((status = ANY (ARRAY['pending'::text, 'accepted'::text, 'revoked'::text, 'expired'::text])));

ALTER TABLE public.testimonials ADD CONSTRAINT testimonials_pkey PRIMARY KEY (id);
ALTER TABLE public.testimonials ADD CONSTRAINT testimonials_status_check CHECK ((status = ANY (ARRAY['approved'::text, 'flagged'::text, 'rejected'::text])));
ALTER TABLE public.testimonials ADD CONSTRAINT other_business_type_length CHECK (((other_business_type IS NULL) OR (length(other_business_type) <= 30)));

ALTER TABLE public.tier_history ADD CONSTRAINT tier_history_pkey PRIMARY KEY (id);
ALTER TABLE public.tier_history ADD CONSTRAINT tier_history_changed_by_check CHECK ((changed_by = ANY (ARRAY['stripe_webhook'::text, 'admin_override'::text])));

ALTER TABLE public.users ADD CONSTRAINT users_pkey PRIMARY KEY (id);
ALTER TABLE public.users ADD CONSTRAINT users_email_key UNIQUE (email);
ALTER TABLE public.users ADD CONSTRAINT users_billing_interval_check CHECK ((billing_interval = ANY (ARRAY['monthly'::text, 'yearly'::text])));
ALTER TABLE public.users ADD CONSTRAINT users_business_type_check CHECK (((business_type = ANY (ARRAY['salon'::text, 'restaurant'::text, 'gym'::text, 'dentist'::text, 'other'::text])) OR (business_type IS NULL)));
ALTER TABLE public.users ADD CONSTRAINT users_email_alert_filter_check CHECK ((email_alert_filter = ANY (ARRAY['all'::text, 'bad_only'::text])));
ALTER TABLE public.users ADD CONSTRAINT users_email_digest_day_check CHECK ((email_digest_day = ANY (ARRAY['monday'::text, 'tuesday'::text, 'wednesday'::text, 'thursday'::text, 'friday'::text, 'saturday'::text, 'sunday'::text])));
ALTER TABLE public.users ADD CONSTRAINT users_email_digest_preference_check CHECK ((email_digest_preference = ANY (ARRAY['instant'::text, 'daily'::text, 'weekly'::text])));
ALTER TABLE public.users ADD CONSTRAINT users_subscription_tier_check CHECK ((subscription_tier = ANY (ARRAY['noob'::text, 'chad'::text, 'gigachad'::text, 'lifetime'::text])));

ALTER TABLE public.waitlist ADD CONSTRAINT waitlist_pkey PRIMARY KEY (id);
ALTER TABLE public.waitlist ADD CONSTRAINT waitlist_email_key UNIQUE (email);
ALTER TABLE public.waitlist ADD CONSTRAINT waitlist_business_type_check CHECK (((business_type IS NULL) OR (business_type = ANY (ARRAY['salon'::text, 'restaurant'::text, 'gym'::text, 'dentist'::text, 'other'::text]))));
ALTER TABLE public.waitlist ADD CONSTRAINT waitlist_cohort_check CHECK ((cohort = ANY (ARRAY['beta'::text, 'launch'::text])));
ALTER TABLE public.waitlist ADD CONSTRAINT waitlist_country_check CHECK (((country IS NULL) OR (country = ANY (ARRAY['US'::text, 'CA'::text, 'UK'::text, 'AU'::text, 'other'::text]))));
ALTER TABLE public.waitlist ADD CONSTRAINT waitlist_referral_code_format CHECK (((referral_code IS NULL) OR (referral_code ~ '^[0-9A-F]{8}$'::text)));
ALTER TABLE public.waitlist ADD CONSTRAINT waitlist_referral_source_check CHECK (((referral_source IS NULL) OR (referral_source = ANY (ARRAY['instagram'::text, 'facebook'::text, 'tiktok'::text, 'youtube'::text, 'x'::text, 'linkedin'::text, 'google'::text, 'friend'::text, 'other'::text]))));


-- ============================================================================
-- 4. FOREIGN KEYS
-- ============================================================================

ALTER TABLE public.users ADD CONSTRAINT users_id_fkey FOREIGN KEY (id) REFERENCES auth.users(id) ON DELETE CASCADE;

ALTER TABLE public.business_members ADD CONSTRAINT business_members_business_id_fkey FOREIGN KEY (business_id) REFERENCES businesses(id) ON DELETE CASCADE;
ALTER TABLE public.business_members ADD CONSTRAINT business_members_user_id_fkey FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE;
ALTER TABLE public.business_members ADD CONSTRAINT business_members_invited_by_fkey FOREIGN KEY (invited_by) REFERENCES users(id);

ALTER TABLE public.reviews ADD CONSTRAINT reviews_business_id_fkey FOREIGN KEY (business_id) REFERENCES businesses(id) ON DELETE CASCADE;
ALTER TABLE public.reviews ADD CONSTRAINT reviews_user_id_fkey FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE;

ALTER TABLE public.ai_responses ADD CONSTRAINT ai_responses_business_id_fkey FOREIGN KEY (business_id) REFERENCES businesses(id) ON DELETE CASCADE;
ALTER TABLE public.ai_responses ADD CONSTRAINT ai_responses_review_id_fkey FOREIGN KEY (review_id) REFERENCES reviews(id) ON DELETE CASCADE;
ALTER TABLE public.ai_responses ADD CONSTRAINT ai_responses_user_id_fkey FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE;

ALTER TABLE public.api_usage ADD CONSTRAINT api_usage_business_id_fkey FOREIGN KEY (business_id) REFERENCES businesses(id) ON DELETE CASCADE;

ALTER TABLE public.tier_history ADD CONSTRAINT tier_history_business_id_fkey FOREIGN KEY (business_id) REFERENCES businesses(id) ON DELETE CASCADE;
ALTER TABLE public.tier_history ADD CONSTRAINT tier_history_user_id_fkey FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE;

ALTER TABLE public.team_invites ADD CONSTRAINT team_invites_business_id_fkey FOREIGN KEY (business_id) REFERENCES businesses(id) ON DELETE CASCADE;
ALTER TABLE public.team_invites ADD CONSTRAINT team_invites_invited_by_fkey FOREIGN KEY (invited_by) REFERENCES auth.users(id);

ALTER TABLE public.testimonials ADD CONSTRAINT testimonials_business_id_fkey FOREIGN KEY (business_id) REFERENCES businesses(id) ON DELETE CASCADE;
ALTER TABLE public.testimonials ADD CONSTRAINT testimonials_submitted_by_user_id_fkey FOREIGN KEY (submitted_by_user_id) REFERENCES users(id) ON DELETE CASCADE;

ALTER TABLE public.blocked_businesses ADD CONSTRAINT blocked_businesses_business_id_fkey FOREIGN KEY (business_id) REFERENCES businesses(id) ON DELETE CASCADE;
ALTER TABLE public.blocked_businesses ADD CONSTRAINT blocked_businesses_blocked_by_fkey FOREIGN KEY (blocked_by) REFERENCES auth.users(id) ON DELETE SET NULL;

ALTER TABLE public.appeals ADD CONSTRAINT appeals_blocked_business_id_fkey FOREIGN KEY (blocked_business_id) REFERENCES blocked_businesses(id) ON DELETE CASCADE;
ALTER TABLE public.appeals ADD CONSTRAINT appeals_decided_by_fkey FOREIGN KEY (decided_by) REFERENCES auth.users(id) ON DELETE SET NULL;

ALTER TABLE public.disputes ADD CONSTRAINT disputes_business_id_fkey FOREIGN KEY (business_id) REFERENCES businesses(id) ON DELETE SET NULL;

ALTER TABLE public.risk_signals ADD CONSTRAINT risk_signals_business_id_fkey FOREIGN KEY (business_id) REFERENCES businesses(id) ON DELETE CASCADE;

ALTER TABLE public.signup_attempts ADD CONSTRAINT signup_attempts_business_id_fkey FOREIGN KEY (business_id) REFERENCES businesses(id) ON DELETE SET NULL;
ALTER TABLE public.signup_attempts ADD CONSTRAINT signup_attempts_reviewed_by_fkey FOREIGN KEY (reviewed_by) REFERENCES auth.users(id) ON DELETE SET NULL;

ALTER TABLE public.ip_rate_limit_events ADD CONSTRAINT ip_rate_limit_events_business_id_fkey FOREIGN KEY (business_id) REFERENCES businesses(id) ON DELETE SET NULL;
ALTER TABLE public.ip_rate_limit_events ADD CONSTRAINT ip_rate_limit_events_reviewed_by_fkey FOREIGN KEY (reviewed_by) REFERENCES auth.users(id);

ALTER TABLE public.competitors ADD CONSTRAINT competitors_business_id_fkey FOREIGN KEY (business_id) REFERENCES businesses(id) ON DELETE CASCADE;
ALTER TABLE public.competitors ADD CONSTRAINT competitors_added_by_fkey FOREIGN KEY (added_by) REFERENCES auth.users(id) ON DELETE SET NULL;

ALTER TABLE public.competitor_snapshots ADD CONSTRAINT competitor_snapshots_competitor_id_fkey FOREIGN KEY (competitor_id) REFERENCES competitors(id) ON DELETE CASCADE;
ALTER TABLE public.competitor_snapshots ADD CONSTRAINT competitor_snapshots_business_id_fkey FOREIGN KEY (business_id) REFERENCES businesses(id) ON DELETE CASCADE;


-- ============================================================================
-- 5. INDEXES
-- ============================================================================

CREATE INDEX competitors_business_id_idx ON public.competitors USING btree (business_id);
CREATE INDEX idx_ai_responses_review_id ON public.ai_responses USING btree (review_id);
CREATE INDEX idx_ai_responses_user_id ON public.ai_responses USING btree (user_id);
CREATE INDEX idx_api_usage_business_date ON public.api_usage USING btree (business_id, date);
CREATE INDEX idx_appeals_pending ON public.appeals USING btree (submitted_at DESC) WHERE (status = 'pending'::text);
CREATE INDEX idx_competitor_snapshots_business_id ON public.competitor_snapshots USING btree (business_id);
CREATE INDEX idx_competitor_snapshots_captured_at ON public.competitor_snapshots USING btree (captured_at);
CREATE INDEX idx_competitor_snapshots_competitor_captured ON public.competitor_snapshots USING btree (competitor_id, captured_at DESC);
CREATE INDEX idx_ip_rate_limit_events_attempted ON public.ip_rate_limit_events USING btree (attempted_at DESC);
CREATE INDEX idx_ip_rate_limit_events_ip ON public.ip_rate_limit_events USING btree (ip_address);
CREATE INDEX idx_outreach_generations_created_at ON public.outreach_generations USING btree (created_at DESC);
CREATE INDEX idx_reviews_business_date ON public.reviews USING btree (business_id, review_date DESC);
CREATE INDEX idx_reviews_user_date ON public.reviews USING btree (user_id, review_date DESC);
CREATE INDEX idx_reviews_user_id ON public.reviews USING btree (user_id);
CREATE INDEX idx_risk_signals_business_created ON public.risk_signals USING btree (business_id, created_at DESC);
CREATE INDEX idx_service_health_log_checked_at ON public.service_health_log USING btree (checked_at DESC);
CREATE INDEX idx_service_health_log_service_checked_at ON public.service_health_log USING btree (service, checked_at DESC);
CREATE INDEX idx_signup_attempts_business_id ON public.signup_attempts USING btree (business_id) WHERE (business_id IS NOT NULL);
CREATE INDEX idx_signup_attempts_ip_attempted ON public.signup_attempts USING btree (ip_address, attempted_at DESC);
CREATE INDEX idx_signup_attempts_reviewed ON public.signup_attempts USING btree (reviewed) WHERE (reviewed = false);
CREATE INDEX idx_team_invites_business_status ON public.team_invites USING btree (business_id, status);
CREATE INDEX idx_team_invites_token ON public.team_invites USING btree (token);
CREATE INDEX testimonials_business_id_idx ON public.testimonials USING btree (business_id);
CREATE INDEX testimonials_status_idx ON public.testimonials USING btree (status);

CREATE UNIQUE INDEX businesses_stripe_customer_uniq ON public.businesses USING btree (stripe_customer_id) WHERE (stripe_customer_id IS NOT NULL);
CREATE UNIQUE INDEX idx_businesses_slug_unique ON public.businesses USING btree (slug) WHERE (slug IS NOT NULL);
CREATE UNIQUE INDEX idx_team_invites_unique_pending ON public.team_invites USING btree (business_id, lower(email)) WHERE (status = 'pending'::text);
CREATE UNIQUE INDEX reviews_business_external_uniq ON public.reviews USING btree (business_id, external_review_id);
CREATE UNIQUE INDEX waitlist_referral_code_key ON public.waitlist USING btree (referral_code) WHERE (referral_code IS NOT NULL);


-- ============================================================================
-- 6. FUNCTIONS
-- ============================================================================

CREATE OR REPLACE FUNCTION public.current_user_business_id()
 RETURNS uuid
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
  SELECT business_id
  FROM public.business_members
  WHERE user_id = auth.uid()
  LIMIT 1
$function$;

CREATE OR REPLACE FUNCTION public.get_public_business_info(business_id uuid)
 RETURNS TABLE(id uuid, name text, review_url text, slug text)
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  SELECT
    b.id,
    b.name,
    COALESCE(
      NULLIF(b.gbp_new_review_uri, ''),
      CASE
        WHEN NULLIF(b.gbp_place_id, '') IS NOT NULL
          THEN 'https://search.google.com/local/writereview?placeid=' || b.gbp_place_id
      END
    ) AS review_url,
    b.slug
  FROM public.businesses b
  WHERE b.id = business_id;
$function$;

CREATE OR REPLACE FUNCTION public.generate_business_referral_code()
 RETURNS text
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
DECLARE
  new_code text;
  code_exists boolean;
  attempts integer := 0;
BEGIN
  LOOP
    new_code := upper(substring(md5(random()::text || clock_timestamp()::text) from 1 for 8));
    SELECT EXISTS(SELECT 1 FROM public.businesses WHERE referral_code = new_code) INTO code_exists;
    EXIT WHEN NOT code_exists;
    attempts := attempts + 1;
    IF attempts > 10 THEN
      RAISE EXCEPTION 'Could not generate unique referral code after 10 attempts';
    END IF;
  END LOOP;
  RETURN new_code;
END;
$function$;

CREATE OR REPLACE FUNCTION public.handle_new_user()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
DECLARE
  new_business_id uuid;
  has_pending_invite boolean;
  ref_code text;
  incoming_ref text;
  valid_ref text;
BEGIN
  -- Always create the public.users row (profile)
  INSERT INTO public.users (id, email, business_name)
  VALUES (new.id, new.email, new.raw_user_meta_data->>'business_name');

  -- Check if this email has a pending, unexpired team invite
  SELECT EXISTS (
    SELECT 1
    FROM public.team_invites
    WHERE lower(email) = lower(new.email)
      AND status = 'pending'
      AND expires_at > now()
  ) INTO has_pending_invite;

  IF has_pending_invite THEN
    RETURN new;
  END IF;

  -- Generate unique referral code for this new business
  ref_code := public.generate_business_referral_code();

  -- Validate incoming referral code: only accept if it matches an existing business
  incoming_ref := new.raw_user_meta_data->>'referred_by';
  IF incoming_ref IS NOT NULL AND length(incoming_ref) = 8 THEN
    SELECT referral_code INTO valid_ref
    FROM public.businesses
    WHERE referral_code = upper(incoming_ref);
  ELSE
    valid_ref := NULL;
  END IF;

  -- Normal signup path: create business + owner membership
  INSERT INTO public.businesses (name, business_type, subscription_tier, subscription_status, referral_code, referred_by)
  VALUES (
    COALESCE(new.raw_user_meta_data->>'business_name', 'My Business'),
    COALESCE(new.raw_user_meta_data->>'business_type', 'other'),
    'noob',
    'inactive',
    ref_code,
    valid_ref
  )
  RETURNING id INTO new_business_id;

  -- Increment referrer's counter if a valid referral code was used
  IF valid_ref IS NOT NULL THEN
    UPDATE public.businesses
    SET successful_referrals = successful_referrals + 1
    WHERE referral_code = valid_ref;
  END IF;

  INSERT INTO public.business_members (business_id, user_id, role)
  VALUES (new_business_id, new.id, 'owner');

  RETURN new;
END;
$function$;


-- ============================================================================
-- 7. TRIGGERS
-- Lives on auth.users, not public. pg_dump --schema=public omits this.
-- ============================================================================

DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;
CREATE TRIGGER on_auth_user_created
  AFTER INSERT ON auth.users
  FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();


-- ============================================================================
-- 8. ROW LEVEL SECURITY — ENABLE
-- ============================================================================

ALTER TABLE public.ai_responses ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.api_usage ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.appeals ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.blocked_businesses ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.business_members ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.businesses ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.competitor_snapshots ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.competitors ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.disputes ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.help_feedback ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.ip_rate_limit_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.ip_usage ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.outreach_generations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.reviews ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.risk_signals ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.service_health_log ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.signup_attempts ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.team_invites ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.testimonials ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.tier_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.users ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.waitlist ENABLE ROW LEVEL SECURITY;

-- NOTE: appeals, disputes, ip_rate_limit_events, ip_usage, outreach_generations
-- and risk_signals have RLS enabled with ZERO policies = deny-all to anon and
-- authenticated. Intentional: these are service-role-only tables reached from
-- server routes. Do not "fix" by adding policies without a reason.


-- ============================================================================
-- 9. ROW LEVEL SECURITY — POLICIES
-- ============================================================================

-- users
CREATE POLICY "Users can view own profile" ON public.users AS PERMISSIVE FOR SELECT TO public USING ((auth.uid() = id));
CREATE POLICY "Users can insert own profile" ON public.users AS PERMISSIVE FOR INSERT TO authenticated WITH CHECK ((auth.uid() = id));
CREATE POLICY "Users can update own profile" ON public.users AS PERMISSIVE FOR UPDATE TO public USING ((auth.uid() = id));
CREATE POLICY "team members can read each other" ON public.users AS PERMISSIVE FOR SELECT TO public USING ((EXISTS ( SELECT 1
   FROM (business_members bm_self
     JOIN business_members bm_other ON ((bm_self.business_id = bm_other.business_id)))
  WHERE ((bm_self.user_id = auth.uid()) AND (bm_other.user_id = users.id)))));

-- businesses
CREATE POLICY "members can read own business" ON public.businesses AS PERMISSIVE FOR SELECT TO public USING ((id = current_user_business_id()));
CREATE POLICY "owner can update own business" ON public.businesses AS PERMISSIVE FOR UPDATE TO public USING (((id = current_user_business_id()) AND (EXISTS ( SELECT 1
   FROM business_members
  WHERE ((business_members.user_id = auth.uid()) AND (business_members.role = 'owner'::text)))))) WITH CHECK (((id = current_user_business_id()) AND (EXISTS ( SELECT 1
   FROM business_members
  WHERE ((business_members.user_id = auth.uid()) AND (business_members.role = 'owner'::text))))));
CREATE POLICY "service_role full access businesses" ON public.businesses AS PERMISSIVE FOR ALL TO public USING ((auth.role() = 'service_role'::text)) WITH CHECK ((auth.role() = 'service_role'::text));

-- business_members
CREATE POLICY "members can read own team" ON public.business_members AS PERMISSIVE FOR SELECT TO public USING ((business_id = current_user_business_id()));
CREATE POLICY "users can read own membership" ON public.business_members AS PERMISSIVE FOR SELECT TO public USING ((user_id = auth.uid()));
CREATE POLICY "service_role full access business_members" ON public.business_members AS PERMISSIVE FOR ALL TO public USING ((auth.role() = 'service_role'::text)) WITH CHECK ((auth.role() = 'service_role'::text));

-- reviews
CREATE POLICY "Users can view own reviews" ON public.reviews AS PERMISSIVE FOR SELECT TO public USING ((current_user_business_id() = business_id));
CREATE POLICY "Users can insert own reviews" ON public.reviews AS PERMISSIVE FOR INSERT TO public WITH CHECK ((current_user_business_id() = business_id));
CREATE POLICY "Users can update own reviews" ON public.reviews AS PERMISSIVE FOR UPDATE TO public USING ((current_user_business_id() = business_id));

-- ai_responses
CREATE POLICY "Users can view own ai_responses" ON public.ai_responses AS PERMISSIVE FOR SELECT TO public USING ((current_user_business_id() = business_id));
CREATE POLICY "Users can insert own ai_responses" ON public.ai_responses AS PERMISSIVE FOR INSERT TO public WITH CHECK ((current_user_business_id() = business_id));
CREATE POLICY "Users can update own ai_responses" ON public.ai_responses AS PERMISSIVE FOR UPDATE TO public USING ((current_user_business_id() = business_id));

-- api_usage
CREATE POLICY "service_role full access" ON public.api_usage AS PERMISSIVE FOR ALL TO service_role USING (true) WITH CHECK (true);

-- tier_history
CREATE POLICY "service_role full access tier_history" ON public.tier_history AS PERMISSIVE FOR ALL TO public USING ((auth.role() = 'service_role'::text)) WITH CHECK ((auth.role() = 'service_role'::text));

-- team_invites
CREATE POLICY "owner can read own business invites" ON public.team_invites AS PERMISSIVE FOR SELECT TO public USING (((business_id = current_user_business_id()) AND (EXISTS ( SELECT 1
   FROM business_members
  WHERE ((business_members.business_id = team_invites.business_id) AND (business_members.user_id = auth.uid()) AND (business_members.role = 'owner'::text))))));
CREATE POLICY "owner can create invites" ON public.team_invites AS PERMISSIVE FOR INSERT TO public WITH CHECK (((business_id = current_user_business_id()) AND (EXISTS ( SELECT 1
   FROM business_members
  WHERE ((business_members.business_id = team_invites.business_id) AND (business_members.user_id = auth.uid()) AND (business_members.role = 'owner'::text))))));
CREATE POLICY "owner can update own business invites" ON public.team_invites AS PERMISSIVE FOR UPDATE TO public USING (((business_id = current_user_business_id()) AND (EXISTS ( SELECT 1
   FROM business_members
  WHERE ((business_members.business_id = team_invites.business_id) AND (business_members.user_id = auth.uid()) AND (business_members.role = 'owner'::text))))));
CREATE POLICY "service_role full access team_invites" ON public.team_invites AS PERMISSIVE FOR ALL TO public USING ((auth.role() = 'service_role'::text)) WITH CHECK ((auth.role() = 'service_role'::text));

-- testimonials
CREATE POLICY "public can read approved testimonials" ON public.testimonials AS PERMISSIVE FOR SELECT TO anon, authenticated USING ((status = 'approved'::text));
CREATE POLICY "users can read own testimonials" ON public.testimonials AS PERMISSIVE FOR SELECT TO authenticated USING ((submitted_by_user_id = auth.uid()));
CREATE POLICY "members can insert own testimonial" ON public.testimonials AS PERMISSIVE FOR INSERT TO authenticated WITH CHECK (((submitted_by_user_id = auth.uid()) AND (business_id = current_user_business_id())));

-- waitlist
CREATE POLICY "Service role full access to waitlist" ON public.waitlist AS PERMISSIVE FOR ALL TO service_role USING (true) WITH CHECK (true);

-- blocked_businesses
CREATE POLICY blocked_businesses_self_read ON public.blocked_businesses AS PERMISSIVE FOR SELECT TO authenticated USING (((business_id = current_user_business_id()) AND (lifted_at IS NULL)));

-- signup_attempts (admin gate is a hardcoded email — see note below)
CREATE POLICY signup_attempts_admin_select ON public.signup_attempts AS PERMISSIVE FOR SELECT TO authenticated USING ((EXISTS ( SELECT 1
   FROM auth.users
  WHERE ((users.id = auth.uid()) AND ((users.email)::text = 'nishantaduttaa@gmail.com'::text)))));
CREATE POLICY signup_attempts_admin_update ON public.signup_attempts AS PERMISSIVE FOR UPDATE TO authenticated USING ((EXISTS ( SELECT 1
   FROM auth.users
  WHERE ((users.id = auth.uid()) AND ((users.email)::text = 'nishantaduttaa@gmail.com'::text)))));

-- service_health_log
CREATE POLICY "Public can read service health log" ON public.service_health_log AS PERMISSIVE FOR SELECT TO anon, authenticated USING (true);

-- help_feedback
CREATE POLICY allow_public_insert ON public.help_feedback AS PERMISSIVE FOR INSERT TO public WITH CHECK (true);

-- competitors
CREATE POLICY "Users can view own competitors" ON public.competitors AS PERMISSIVE FOR SELECT TO public USING ((current_user_business_id() = business_id));
CREATE POLICY "Users can insert own competitors" ON public.competitors AS PERMISSIVE FOR INSERT TO public WITH CHECK ((current_user_business_id() = business_id));
CREATE POLICY "Users can delete own competitors" ON public.competitors AS PERMISSIVE FOR DELETE TO public USING ((current_user_business_id() = business_id));

-- competitor_snapshots
CREATE POLICY "Users can view own competitor_snapshots" ON public.competitor_snapshots AS PERMISSIVE FOR SELECT TO public USING ((current_user_business_id() = business_id));

-- ============================================================================
-- END OF SCHEMA
-- ============================================================================
