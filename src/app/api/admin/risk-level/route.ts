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
  if (!body || typeof body.business_id !== 'string' || typeof body.risk_level !== 'string') {
    return NextResponse.json({ error: 'invalid payload' }, { status: 400 })
  }
  if (!['green', 'yellow', 'red'].includes(body.risk_level)) {
    return NextResponse.json({ error: 'invalid risk_level' }, { status: 400 })
  }

  const db = createServiceClient()
  const { error } = await db
    .from('businesses')
    .update({ risk_level: body.risk_level })
    .eq('id', body.business_id)
  if (error) return NextResponse.json({ error: error.message }, { status: 500 })

  if (body.risk_level !== 'green') {
    await db.from('risk_signals').insert({
      business_id: body.business_id,
      signal_type: 'manual_flag',
      severity: body.risk_level === 'red' ? 'high' : 'medium',
      payload: { set_by: user.email },
    })
  }

  return NextResponse.json({ success: true })
}
