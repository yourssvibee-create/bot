import { createClient } from '@/lib/supabase/server'

type MemberSuccess = {
  userId: string
  businessId: string
  role: string
  error?: never
}

type MemberError = {
  userId?: never
  businessId?: never
  role?: never
  error: { status: number; message: string }
}

export async function requireMember(): Promise<MemberSuccess | MemberError> {
  const supabase = await createClient()

  const { data: { user }, error: authError } = await supabase.auth.getUser()

  if (authError || !user) {
    return { error: { status: 401, message: 'Unauthorized' } }
  }

  const { data: membership, error: memberError } = await supabase
    .from('business_members')
    .select('business_id, role')
    .eq('user_id', user.id)
    .single()

  if (memberError || !membership) {
    return { error: { status: 403, message: 'No business membership found' } }
  }

  return {
    userId: user.id,
    businessId: membership.business_id as string,
    role: membership.role as string,
  }
}
