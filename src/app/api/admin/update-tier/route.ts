import { NextRequest } from 'next/server'
import { createClient } from '@/lib/supabase/server'
import { createClient as createServiceClient } from '@supabase/supabase-js'

const ADMIN_EMAIL = 'nishantaduttaa@gmail.com'

const VALID_TIERS = ['noob', 'chad', 'gigachad'] as const
type Tier = typeof VALID_TIERS[number]

export async function POST(req: NextRequest) {
  try {
    const supabase = await createClient()
    const { data: { user } } = await supabase.auth.getUser()

    if (!user || user.email !== ADMIN_EMAIL) {
      return new Response('Forbidden', { status: 403 })
    }

    const body = await req.json()
    const { userId, tier } = body as { userId: string; tier: string }

    if (!userId || typeof userId !== 'string') {
      return Response.json({ error: 'userId is required' }, { status: 400 })
    }

    if (!VALID_TIERS.includes(tier as Tier)) {
      return Response.json({ error: 'Invalid tier' }, { status: 400 })
    }

    const supabaseAdmin = createServiceClient(
      process.env.NEXT_PUBLIC_SUPABASE_URL!,
      process.env.SUPABASE_SERVICE_ROLE_KEY!,
      { auth: { autoRefreshToken: false, persistSession: false } }
    )

    // Find the user's business
    const { data: membership, error: lookupError } = await supabaseAdmin
      .from('business_members')
      .select('business_id')
      .eq('user_id', userId)
      .single()

    if (lookupError || !membership) {
      return Response.json({ error: 'No business found for this user' }, { status: 404 })
    }

    const businessId = membership.business_id

    // Read current tier for history log
    const { data: currentBusiness } = await supabaseAdmin
      .from('businesses')
      .select('subscription_tier')
      .eq('id', businessId)
      .single()
    const fromTier = currentBusiness?.subscription_tier ?? null

    const { error } = await supabaseAdmin
      .from('businesses')
      .update({ subscription_tier: tier })
      .eq('id', businessId)

    if (error) {
      console.error('Failed to update business tier:', error)
      return Response.json({ error: error.message }, { status: 500 })
    }

    // INSTANT CUTOFF: if downgrading from gigachad, remove members
    if (fromTier === 'gigachad' && tier !== 'gigachad') {
      const { error: removeError } = await supabaseAdmin
        .from('business_members')
        .delete()
        .eq('business_id', businessId)
        .eq('role', 'member')
      if (removeError) {
        console.error('Failed to remove members on admin downgrade:', removeError)
      }
    }

    const { error: historyError } = await supabaseAdmin.from('tier_history').insert({
      user_id: userId,
      business_id: businessId,
      from_tier: fromTier,
      to_tier: tier,
      changed_by: 'admin_override',
    })

    if (historyError) {
      console.error('Failed to log tier history:', historyError)
    }

    return Response.json({ ok: true })
  } catch (err) {
    console.error('update-tier handler error:', err)
    return Response.json({ error: 'Internal server error' }, { status: 500 })
  }
}
