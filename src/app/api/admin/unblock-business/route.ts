import { NextRequest, NextResponse } from 'next/server'
import { createServiceClient, createClient } from '@/lib/supabase/server'

const FOUNDER_EMAIL = 'nishantaduttaa@gmail.com'

export async function POST(req: NextRequest) {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()
  if (!user || user.email !== FOUNDER_EMAIL) {
    return NextResponse.json({ error: 'unauthorized' }, { status: 403 })
  }

  const body = await req.json().catch(() => null)
  if (!body || typeof body.blocked_id !== 'string') {
    return NextResponse.json({ error: 'invalid payload' }, { status: 400 })
  }

  const db = createServiceClient()

  // Find the block row to get business_id and tier snapshot
  const { data: blockRow, error: lookupErr } = await db
    .from('blocked_businesses')
    .select('business_id, tier_at_block')
    .eq('id', body.blocked_id)
    .maybeSingle()
  if (lookupErr || !blockRow) {
    return NextResponse.json({ error: 'block record not found' }, { status: 404 })
  }

  const restoredTier = (blockRow as unknown as { business_id: string; tier_at_block: string | null }).tier_at_block ?? 'noob'

  // Soft-delete block row — preserve for audit trail
  const { error: liftErr } = await db
    .from('blocked_businesses')
    .update({ lifted_at: new Date().toISOString(), lifted_reason: 'admin_unblock', lifted_by: user.id })
    .eq('id', body.blocked_id)
  if (liftErr) {
    return NextResponse.json({ error: liftErr.message }, { status: 500 })
  }

  // Restore business — reinstate tier as goodwill, mark active
  await db
    .from('businesses')
    .update({ risk_level: 'green', subscription_status: 'active', subscription_tier: restoredTier })
    .eq('id', blockRow.business_id)

  // Audit-log the unblock via manual_flag with payload note
  await db.from('risk_signals').insert({
    business_id: blockRow.business_id,
    signal_type: 'manual_flag',
    severity: 'low',
    payload: { action: 'unblock', by: user.email },
  })

  return NextResponse.json({ success: true, business_id: blockRow.business_id })
}
