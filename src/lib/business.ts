import type { SupabaseClient } from '@supabase/supabase-js'

export type BusinessRole = 'owner' | 'member'

export type BusinessContext = {
  businessId: string
  role: BusinessRole
}

/**
 * Returns the business_id and role for the current authenticated user.
 * Returns null if the user has no business membership (shouldn't happen after Day 24 migration
 * but possible during signup transition).
 *
 * Use this in:
 *   - Server components: const ctx = await getBusinessContext(supabase)
 *   - API routes: const ctx = await getBusinessContext(supabase)
 *
 * If ctx is null, redirect to /onboarding or return 401.
 */
export async function getBusinessContext(
  supabase: SupabaseClient
): Promise<BusinessContext | null> {
  const { data: { user }, error: authError } = await supabase.auth.getUser()

  if (authError || !user) return null

  const { data, error } = await supabase
    .from('business_members')
    .select('business_id, role')
    .eq('user_id', user.id)
    .single()

  if (error || !data) return null

  return {
    businessId: data.business_id as string,
    role: data.role as BusinessRole,
  }
}

/**
 * Returns just the business_id. Convenience wrapper.
 */
export async function getBusinessId(
  supabase: SupabaseClient
): Promise<string | null> {
  const ctx = await getBusinessContext(supabase)
  return ctx?.businessId ?? null
}

/**
 * Returns just the role. Convenience wrapper.
 */
export async function getUserRole(
  supabase: SupabaseClient
): Promise<BusinessRole | null> {
  const ctx = await getBusinessContext(supabase)
  return ctx?.role ?? null
}

/**
 * Returns the full business record (tier, status, name, etc).
 * Use when you need more than just the ID.
 */
export async function getBusiness(supabase: SupabaseClient) {
  const ctx = await getBusinessContext(supabase)
  if (!ctx) return null

  const { data, error } = await supabase
    .from('businesses')
    .select('*')
    .eq('id', ctx.businessId)
    .single()

  if (error || !data) return null
  return data
}
