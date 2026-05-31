# Migration Notes — Day 23 Team Accounts Schema

**Status:** DRAFT — do not execute until Day 24, fresh session
**Decisions locked:** No multi-business switcher. Instant cutoff on tier downgrade.

---

## What the migration does

1. Creates `public.businesses` — one row per business, holds subscription/billing state
2. Creates `public.business_members` — joins users to businesses with role (owner/member)
3. Adds `business_id` to `reviews`, `ai_responses`, `tier_history`
4. Migrates all 9 existing users — each gets a business row + owner membership
5. Backfills `business_id` on existing rows in all three tables
6. Makes `business_id` NOT NULL after backfill
7. Updates `handle_new_user` — new signups auto-get a business + owner row
8. Fixes security advisories: search_path, EXECUTE revokes, tier_history RLS policy

---

## Files that need code changes on Day 24

Do NOT touch these today. Reference list for Day 24 only.

- `src/app/(dashboard)/dashboard/page.tsx`
- `src/components/dashboard/DashboardClient.tsx`
- `src/components/dashboard/StatsBar.tsx`
- `src/components/dashboard/RoiCards.tsx`
- `src/components/dashboard/RatingTrend.tsx`
- `src/app/(dashboard)/reviews/page.tsx`
- `src/app/(dashboard)/reviews/ReviewsClient.tsx`
- `src/app/api/draft-reply/route.ts`
- `src/app/api/post-reply/route.ts`
- `src/app/api/send-review-alert/route.ts`
- `src/app/(dashboard)/admin/page.tsx`
- `src/app/(dashboard)/admin/AdminClient.tsx`
- `src/app/api/admin/update-tier/route.ts`
- `src/app/api/webhooks/stripe/route.ts`
- `src/app/(dashboard)/settings/SettingsClient.tsx`

---

## New helper needed on Day 24

Create `src/lib/business.ts`:

```ts
export async function getBusinessId(supabase: SupabaseClient): Promise<string | null> {
  const { data } = await supabase
    .from('business_members')
    .select('business_id')
    .single();
  return data?.business_id ?? null;
}

export async function getUserRole(supabase: SupabaseClient): Promise<'owner' | 'member' | null> {
  const { data } = await supabase
    .from('business_members')
    .select('role')
    .single();
  return (data?.role as 'owner' | 'member') ?? null;
}
```

---

## Stripe webhook changes on Day 24

Current: find user by stripe_customer_id on `users` → update `users.subscription_tier`

New: find business by stripe_customer_id on `businesses` → update `businesses.subscription_tier`
     on downgrade to chad → DELETE FROM business_members WHERE role='member'
     insert tier_history with business_id

---

## Tier downgrade — instant cutoff

```sql
DELETE FROM public.business_members
WHERE business_id = [business_id] AND role = 'member';
```

Fires in Stripe webhook. Resend notifies owner.

---

## Rollback plan

```sql
DROP TABLE IF EXISTS public.business_members;
DROP TABLE IF EXISTS public.businesses;
ALTER TABLE public.reviews DROP COLUMN IF EXISTS business_id;
ALTER TABLE public.ai_responses DROP COLUMN IF EXISTS business_id;
ALTER TABLE public.tier_history DROP COLUMN IF EXISTS business_id;

CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER AS $$
begin
  insert into public.users (id, email, business_name)
  values (new.id, new.email, new.raw_user_meta_data->>'business_name');
  return new;
end;
$$;
```

---

## Verification checklist (Day 24 post-migration)

- [ ] `SELECT COUNT(*) FROM businesses` → 9
- [ ] `SELECT COUNT(*) FROM business_members WHERE role = 'owner'` → 9
- [ ] `SELECT COUNT(*) FROM business_members WHERE business_id IS NULL` → 0
- [ ] `SELECT COUNT(*) FROM ai_responses WHERE business_id IS NULL` → 0
- [ ] All 9 users can still log in and see their dashboard
- [ ] New signup creates business + owner row automatically
- [ ] Stripe webhook updates businesses.subscription_tier correctly
- [ ] tsc --noEmit clean
- [ ] npm run build clean
