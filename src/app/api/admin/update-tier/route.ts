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

    const { data: currentUser } = await supabaseAdmin
      .from('users')
      .select('subscription_tier')
      .eq('id', userId)
      .single()
    const fromTier = currentUser?.subscription_tier ?? null

    const { error } = await supabaseAdmin
      .from('users')
      .update({ subscription_tier: tier })
      .eq('id', userId)

    if (error) {
      console.error('Failed to update tier:', error)
      return Response.json({ error: error.message }, { status: 500 })
    }

    const { error: historyError } = await supabaseAdmin.from('tier_history').insert({
      user_id: userId,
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
