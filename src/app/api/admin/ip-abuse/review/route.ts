import { NextRequest, NextResponse } from 'next/server'
import { createClient, createServiceClient } from '@/lib/supabase/server'

const ADMIN_EMAIL = 'nishantaduttaa@gmail.com'

export async function POST(request: NextRequest) {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()
  if (!user || user.email !== ADMIN_EMAIL) {
    return new NextResponse('Forbidden', { status: 403 })
  }

  const body = await request.json().catch(() => null)
  const ip = body?.ip_address
  if (typeof ip !== 'string' || ip.length === 0) {
    return NextResponse.json({ error: 'invalid_ip' }, { status: 400 })
  }

  const service = createServiceClient()
  const { error } = await service
    .from('ip_rate_limit_events')
    .update({ reviewed: true, reviewed_at: new Date().toISOString(), reviewed_by: user.id })
    .eq('ip_address', ip)
    .eq('reviewed', false)

  if (error) {
    return NextResponse.json({ error: 'update_failed' }, { status: 500 })
  }

  return NextResponse.json({ ok: true })
}
