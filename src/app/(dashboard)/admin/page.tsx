import { createClient } from '@/lib/supabase/server'
import { createClient as createServiceClient } from '@supabase/supabase-js'
import { redirect } from 'next/navigation'
import AdminClient from './AdminClient'

const ADMIN_EMAIL = 'nishantaduttaa@gmail.com'

type RawBusinessMember = {
  user_id: string
  role: string
  business: {
    id: string
    name: string | null
    business_type: string | null
    subscription_tier: string
    subscription_status: string
    stripe_customer_id: string | null
    risk_level: string | null
  } | null
}

type RawUser = {
  id: string
  email: string
  created_at: string
  last_active_date: string | null
}

type RawBlockedRow = {
  id: string
  business_id: string
  reason: string
  blocked_at: string
  blocked_by: string | null
  tier_at_block: string | null
  businesses: { name: string | null } | null
}

type PendingAppeal = {
  id: string
  blocked_business_id: string
  business_id: string
  business_name: string
  submitter_email: string
  message: string
  submitted_at: string
}

type RawAppealRow = {
  id: string
  blocked_business_id: string
  message: string
  submitted_at: string
}

export default async function AdminPage() {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()

  if (!user) {
    redirect('/login?redirectTo=/admin')
  }
  if (user.email !== ADMIN_EMAIL) {
    redirect('/dashboard')
  }

  const supabaseAdmin = createServiceClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.SUPABASE_SERVICE_ROLE_KEY!,
    { auth: { autoRefreshToken: false, persistSession: false } }
  )

  // Fetch all users with their business membership (one query each — small DB, no perf concern)
  const { data: rawUsers, error: usersError } = await supabaseAdmin
    .from('users')
    .select('id, email, created_at, last_active_date')
    .order('created_at', { ascending: false })

  const { data: rawMemberships } = await supabaseAdmin
    .from('business_members')
    .select(`
      user_id,
      role,
      business:businesses (
        id,
        name,
        business_type,
        subscription_tier,
        subscription_status,
        stripe_customer_id,
        risk_level
      )
    `)

  // Index memberships by user_id (each user has exactly one — no multi-business switcher)
  const membershipByUser = new Map<string, RawBusinessMember>()
  for (const m of (rawMemberships ?? []) as unknown as RawBusinessMember[]) {
    membershipByUser.set(m.user_id, m)
  }

  const { data: blockedRows } = await supabaseAdmin
    .from('blocked_businesses')
    .select('business_id')
    .is('lifted_at', null)
  const blockedSet = new Set(((blockedRows ?? []) as { business_id: string }[]).map(r => r.business_id))

  // Shape into the existing AdminClient User type
  const users = ((rawUsers ?? []) as RawUser[]).map(u => {
    const mem = membershipByUser.get(u.id)
    const biz = mem?.business
    return {
      id: u.id,
      email: u.email,
      business_id: biz?.id ?? null,
      business_name: biz?.name ?? null,
      business_type: biz?.business_type ?? null,
      subscription_tier: biz?.subscription_tier ?? 'noob',
      subscription_status: biz?.subscription_status ?? 'inactive',
      risk_level: (biz?.risk_level ?? 'green') as 'green' | 'yellow' | 'red',
      created_at: u.created_at,
      stripe_customer_id: biz?.stripe_customer_id ?? null,
      last_active_date: u.last_active_date ?? null,
      is_blocked: biz?.id ? blockedSet.has(biz.id) : false,
    }
  })

  const { data: tierHistory } = await supabaseAdmin
    .from('tier_history')
    .select('id, user_id, from_tier, to_tier, changed_by, created_at')
    .order('created_at', { ascending: false })
    .limit(100)

  const { data: flaggedTestimonials } = await supabaseAdmin
    .from('testimonials')
    .select('id, business_id, submitted_by_user_id, full_name, review_text, business_type, other_business_type, status, created_at')
    .eq('status', 'flagged')
    .order('created_at', { ascending: false })

  const { data: blockedDetailed } = await supabaseAdmin
    .from('blocked_businesses')
    .select('id, business_id, reason, blocked_at, blocked_by, tier_at_block, businesses(name)')
    .is('lifted_at', null)
    .order('blocked_at', { ascending: false })

  const blockedRows2 = (blockedDetailed ?? []) as unknown as RawBlockedRow[]

  const blockerIds = [...new Set(
    blockedRows2
      .map(r => r.blocked_by)
      .filter((id): id is string => Boolean(id))
  )]
  let blockerEmails: Record<string, string> = {}
  if (blockerIds.length > 0) {
    const { data: blockerUsers } = await supabaseAdmin.auth.admin.listUsers()
    blockerEmails = Object.fromEntries(
      (blockerUsers?.users ?? [])
        .filter(u => blockerIds.includes(u.id))
        .map(u => [u.id, u.email ?? ''])
    )
  }

  const initialBlockedList = blockedRows2.map(r => ({
    id: r.id,
    business_id: r.business_id,
    business_name: r.businesses?.name ?? '(unknown)',
    subscription_tier_at_block: r.tier_at_block ?? 'unknown',
    reason: r.reason,
    blocked_at: r.blocked_at,
    blocked_by_email: r.blocked_by ? (blockerEmails[r.blocked_by] ?? '(unknown)') : '(system)',
  }))

  // Fetch pending appeals
  const { data: rawAppeals } = await supabaseAdmin
    .from('appeals')
    .select('id, blocked_business_id, message, submitted_at')
    .eq('status', 'pending')
    .order('submitted_at', { ascending: false })

  let initialAppeals: PendingAppeal[] = []
  if ((rawAppeals ?? []).length > 0) {
    const appealRows = (rawAppeals ?? []) as RawAppealRow[]
    const blockedBizIds = appealRows.map(a => a.blocked_business_id)

    const { data: blockedBizRows } = await supabaseAdmin
      .from('blocked_businesses')
      .select('id, business_id')
      .in('id', blockedBizIds)

    const blockedBizMap = new Map(((blockedBizRows ?? []) as { id: string; business_id: string }[]).map(r => [r.id, r.business_id]))
    const businessIds = [...new Set(((blockedBizRows ?? []) as { id: string; business_id: string }[]).map(r => r.business_id))]

    const { data: bizRows } = await supabaseAdmin
      .from('businesses')
      .select('id, name')
      .in('id', businessIds)

    const bizMap = new Map(((bizRows ?? []) as { id: string; name: string | null }[]).map(r => [r.id, r.name ?? '(unknown)']))

    const { data: memberRows } = await supabaseAdmin
      .from('business_members')
      .select('business_id, user_id')
      .in('business_id', businessIds)
      .eq('role', 'owner')

    const ownerMap = new Map(((memberRows ?? []) as { business_id: string; user_id: string }[]).map(r => [r.business_id, r.user_id]))
    const ownerUserIds = [...new Set(((memberRows ?? []) as { business_id: string; user_id: string }[]).map(r => r.user_id))]

    const { data: usersData } = await supabaseAdmin.auth.admin.listUsers()
    const emailMap = new Map(
      (usersData?.users ?? [])
        .filter(u => ownerUserIds.includes(u.id))
        .map(u => [u.id, u.email ?? ''])
    )

    initialAppeals = appealRows.map(a => {
      const bizId = blockedBizMap.get(a.blocked_business_id) ?? ''
      const ownerId = ownerMap.get(bizId) ?? ''
      return {
        id: a.id,
        blocked_business_id: a.blocked_business_id,
        business_id: bizId,
        business_name: bizMap.get(bizId) ?? '(unknown)',
        submitter_email: emailMap.get(ownerId) ?? '(unknown)',
        message: a.message,
        submitted_at: a.submitted_at,
      }
    })
  }

  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="font-serif text-3xl text-white">Admin</h1>
          <p className="font-sans text-sm text-gray-500 mt-1">Internal — not visible to customers</p>
        </div>
        {usersError ? (
          <p className="text-red-400 text-sm">Failed to load users: {usersError.message}</p>
        ) : (
          <AdminClient
            initialUsers={users}
            tierHistory={tierHistory ?? []}
            initialFlagged={flaggedTestimonials ?? []}
            initialBlockedList={initialBlockedList}
            initialAppeals={initialAppeals}
          />
        )}
      </div>
    </div>
  )
}
