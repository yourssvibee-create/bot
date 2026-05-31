-- ============================================================
-- DAY 23 MIGRATION: Team Accounts Schema
-- Created: Day 23 — May 31, 2026
-- Status: DRAFT — DO NOT EXECUTE ON PRODUCTION WITHOUT REVIEW
-- Execute: Day 24, fresh session, step by step via Supabase MCP
-- Decisions locked:
--   - No multi-business switcher. One user = one business.
--   - Tier downgrade = instant cutoff. No grace period.
-- ============================================================

CREATE TABLE public.businesses (
  id uuid DEFAULT gen_random_uuid() PRIMARY KEY,
  name text NOT NULL,
  business_type text CHECK (business_type IN ('salon','restaurant','gym','dentist','other')),
  subscription_tier text NOT NULL DEFAULT 'noob' CHECK (subscription_tier IN ('noob','chad','gigachad')),
  subscription_status text NOT NULL DEFAULT 'inactive',
  stripe_customer_id text,
  place_id text,
  created_at timestamptz DEFAULT now()
);

CREATE TABLE public.business_members (
  id uuid DEFAULT gen_random_uuid() PRIMARY KEY,
  business_id uuid NOT NULL REFERENCES public.businesses(id) ON DELETE CASCADE,
  user_id uuid NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
  role text NOT NULL CHECK (role IN ('owner', 'member')),
  invited_by uuid REFERENCES public.users(id),
  joined_at timestamptz DEFAULT now(),
  UNIQUE(business_id, user_id)
);

ALTER TABLE public.businesses ENABLE ROW LEVEL SECURITY;

CREATE POLICY "members can read own business"
  ON public.businesses FOR SELECT
  USING (
    id IN (
      SELECT business_id FROM public.business_members
      WHERE user_id = auth.uid()
    )
  );

CREATE POLICY "owner can update own business"
  ON public.businesses FOR UPDATE
  USING (
    id IN (
      SELECT business_id FROM public.business_members
      WHERE user_id = auth.uid() AND role = 'owner'
    )
  )
  WITH CHECK (
    id IN (
      SELECT business_id FROM public.business_members
      WHERE user_id = auth.uid() AND role = 'owner'
    )
  );

CREATE POLICY "service_role full access businesses"
  ON public.businesses FOR ALL
  USING (auth.role() = 'service_role')
  WITH CHECK (auth.role() = 'service_role');

ALTER TABLE public.business_members ENABLE ROW LEVEL SECURITY;

CREATE POLICY "members can read own business members"
  ON public.business_members FOR SELECT
  USING (
    business_id IN (
      SELECT business_id FROM public.business_members
      WHERE user_id = auth.uid()
    )
  );

CREATE POLICY "service_role full access business_members"
  ON public.business_members FOR ALL
  USING (auth.role() = 'service_role')
  WITH CHECK (auth.role() = 'service_role');

ALTER TABLE public.reviews
  ADD COLUMN business_id uuid REFERENCES public.businesses(id) ON DELETE CASCADE;

ALTER TABLE public.ai_responses
  ADD COLUMN business_id uuid REFERENCES public.businesses(id) ON DELETE CASCADE;

ALTER TABLE public.tier_history
  ADD COLUMN business_id uuid REFERENCES public.businesses(id) ON DELETE CASCADE;

-- nishantaduttaa@gmail.com
WITH new_biz AS (
  INSERT INTO public.businesses (name, business_type, subscription_tier, subscription_status, stripe_customer_id)
  VALUES ('OMINVO', 'other', 'chad', 'active', 'cus_UXAcrBbgSjkJCw')
  RETURNING id
)
INSERT INTO public.business_members (business_id, user_id, role)
SELECT new_biz.id, '00a8ecf9-73a5-4e65-8bd6-606a292695ee', 'owner' FROM new_biz;

-- yourssvibee@gmail.com
WITH new_biz AS (
  INSERT INTO public.businesses (name, business_type, subscription_tier, subscription_status, stripe_customer_id)
  VALUES ('VIBE', 'salon', 'chad', 'active', 'cus_UXpswnHANuZJvT')
  RETURNING id
)
INSERT INTO public.business_members (business_id, user_id, role)
SELECT new_biz.id, '268d2fc8-5036-468c-bf79-b01d3a84d052', 'owner' FROM new_biz;

-- nishantaduttaa+test1@gmail.com
WITH new_biz AS (
  INSERT INTO public.businesses (name, business_type, subscription_tier, subscription_status)
  VALUES ('VIBE', 'other', 'noob', 'inactive')
  RETURNING id
)
INSERT INTO public.business_members (business_id, user_id, role)
SELECT new_biz.id, '60fa0eb5-b108-4348-bec7-b06e52db572c', 'owner' FROM new_biz;

-- curioocoove@gmail.com
WITH new_biz AS (
  INSERT INTO public.businesses (name, business_type, subscription_tier, subscription_status, stripe_customer_id)
  VALUES ('CURIO', 'salon', 'noob', 'inactive', 'cus_UbIrlwN685ZOh7')
  RETURNING id
)
INSERT INTO public.business_members (business_id, user_id, role)
SELECT new_biz.id, '4bdec6fc-5420-4212-9442-456c40cc1e5a', 'owner' FROM new_biz;

-- vibecustomerr@gmail.com
WITH new_biz AS (
  INSERT INTO public.businesses (name, business_type, subscription_tier, subscription_status)
  VALUES ('YOUR VIBE AGAIN', 'salon', 'noob', 'inactive')
  RETURNING id
)
INSERT INTO public.business_members (business_id, user_id, role)
SELECT new_biz.id, 'd1960bb8-5b0d-4e88-b5fd-ce270871009e', 'owner' FROM new_biz;

-- duttanishanta8@gmail.com
WITH new_biz AS (
  INSERT INTO public.businesses (name, business_type, subscription_tier, subscription_status)
  VALUES ('Your', 'gym', 'noob', 'inactive')
  RETURNING id
)
INSERT INTO public.business_members (business_id, user_id, role)
SELECT new_biz.id, 'cc9dc4ff-6aad-4f94-8505-ca477fb51e66', 'owner' FROM new_biz;

-- ominvoo@gmail.com
WITH new_biz AS (
  INSERT INTO public.businesses (name, business_type, subscription_tier, subscription_status)
  VALUES ('OM', 'salon', 'gigachad', 'inactive')
  RETURNING id
)
INSERT INTO public.business_members (business_id, user_id, role)
SELECT new_biz.id, '7854171f-534a-4628-8dc8-6c53585440ac', 'owner' FROM new_biz;

-- duttaruna972@gmail.com
WITH new_biz AS (
  INSERT INTO public.businesses (name, business_type, subscription_tier, subscription_status)
  VALUES ('Iam', 'dentist', 'noob', 'inactive')
  RETURNING id
)
INSERT INTO public.business_members (business_id, user_id, role)
SELECT new_biz.id, '274682f1-94b0-41d8-b1bc-9bca1176d130', 'owner' FROM new_biz;

-- blessingbrahma6@gmail.com
WITH new_biz AS (
  INSERT INTO public.businesses (name, business_type, subscription_tier, subscription_status)
  VALUES ('BLESSING', 'other', 'noob', 'inactive')
  RETURNING id
)
INSERT INTO public.business_members (business_id, user_id, role)
SELECT new_biz.id, 'c0e4f4c5-9786-43f2-be5a-ae675cf31a18', 'owner' FROM new_biz;

UPDATE public.reviews r
SET business_id = bm.business_id
FROM public.business_members bm
WHERE r.user_id = bm.user_id;

UPDATE public.ai_responses ar
SET business_id = bm.business_id
FROM public.business_members bm
WHERE ar.user_id = bm.user_id;

UPDATE public.tier_history th
SET business_id = bm.business_id
FROM public.business_members bm
WHERE th.user_id = bm.user_id;

ALTER TABLE public.reviews ALTER COLUMN business_id SET NOT NULL;
ALTER TABLE public.ai_responses ALTER COLUMN business_id SET NOT NULL;
ALTER TABLE public.tier_history ALTER COLUMN business_id SET NOT NULL;

CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = ''
AS $$
DECLARE
  new_business_id uuid;
BEGIN
  INSERT INTO public.users (id, email, business_name)
  VALUES (new.id, new.email, new.raw_user_meta_data->>'business_name');

  INSERT INTO public.businesses (name, business_type, subscription_tier, subscription_status)
  VALUES (
    COALESCE(new.raw_user_meta_data->>'business_name', 'My Business'),
    COALESCE(new.raw_user_meta_data->>'business_type', 'other'),
    'noob',
    'inactive'
  )
  RETURNING id INTO new_business_id;

  INSERT INTO public.business_members (business_id, user_id, role)
  VALUES (new_business_id, new.id, 'owner');

  RETURN new;
END;
$$;

REVOKE EXECUTE ON FUNCTION public.handle_new_user() FROM PUBLIC;
REVOKE EXECUTE ON FUNCTION public.handle_new_user() FROM authenticated;

CREATE POLICY "service_role full access tier_history"
  ON public.tier_history FOR ALL
  USING (auth.role() = 'service_role')
  WITH CHECK (auth.role() = 'service_role');

-- VERIFICATION (run manually after Day 24 execution):
-- SELECT COUNT(*) FROM public.businesses;                                    -- expect 9
-- SELECT COUNT(*) FROM public.business_members WHERE role = 'owner';         -- expect 9
-- SELECT COUNT(*) FROM public.ai_responses WHERE business_id IS NULL;        -- expect 0
