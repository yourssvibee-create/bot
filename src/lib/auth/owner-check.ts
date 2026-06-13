import { createClient } from '@/lib/supabase/server'

type OwnerSuccess = {
  userId: string
  businessId: string
  tier: string
  error?: never
}

type OwnerError = {
  userId?: never
  businessId?: never
  tier?: never
  error: { status: number; message: string }
}

export async function requireBusinessOwner(): Promise<OwnerSuccess | OwnerError> {
  const supabase = await createClient()

  const {
    data: { user },
    error: authError,
  } = await supabase.auth.getUser()

  if (authError || !user) {
    return { error: { status: 401, message: 'Unauthorized' } }
  }

  const { data: membership, error: memberError } = await supabase
    .from('business_members')
    .select('business_id, role')
    .eq('user_id', user.id)
    .eq('role', 'owner')
    .single()

  if (memberError || !membership) {
    return { error: { status: 403, message: 'Not a business owner' } }
  }

  const { data: business, error: bizError } = await supabase
    .from('businesses')
    .select('subscription_tier')
    .eq('id', membership.business_id)
    .single()

  if (bizError || !business) {
    return { error: { status: 403, message: 'Not a business owner' } }
  }

  if (business.subscription_tier !== 'gigachad') {
    return { error: { status: 403, message: 'GigaChad tier required for team features' } }
  }

  return {
    userId: user.id,
    businessId: membership.business_id as string,
    tier: business.subscription_tier as string,
  }
}

export async function requireOwnerAnyTier(): Promise<OwnerSuccess | OwnerError> {
  const supabase = await createClient()

  const {
    data: { user },
    error: authError,
  } = await supabase.auth.getUser()

  if (authError || !user) {
    return { error: { status: 401, message: 'Unauthorized' } }
  }

  const { data: membership, error: memberError } = await supabase
    .from('business_members')
    .select('business_id, role')
    .eq('user_id', user.id)
    .eq('role', 'owner')
    .single()

  if (memberError || !membership) {
    return { error: { status: 403, message: 'Only the business owner can perform this action' } }
  }

  const { data: business, error: bizError } = await supabase
    .from('businesses')
    .select('subscription_tier')
    .eq('id', membership.business_id)
    .single()

  if (bizError || !business) {
    return { error: { status: 403, message: 'Only the business owner can perform this action' } }
  }

  return {
    userId: user.id,
    businessId: membership.business_id as string,
    tier: business.subscription_tier as string,
  }
}
