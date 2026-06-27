import { NextRequest } from 'next/server'
import { createClient, createServiceClient } from '@/lib/supabase/server'

const ADMIN_EMAIL = 'nishantaduttaa@gmail.com'

export async function POST(req: NextRequest) {
  try {
    const supabase = await createClient()
    const { data: { user } } = await supabase.auth.getUser()
    if (!user || user.email !== ADMIN_EMAIL) {
      return new Response('Forbidden', { status: 403 })
    }

    const body = await req.json()
    const { ip_address } = body ?? {}
    if (typeof ip_address !== 'string' || !ip_address) {
      return Response.json({ error: 'ip_address required' }, { status: 400 })
    }

    const serviceClient = createServiceClient()
    const { error } = await serviceClient
      .from('signup_attempts')
      .update({
        reviewed: true,
        reviewed_at: new Date().toISOString(),
        reviewed_by: user.id,
      })
      .eq('ip_address', ip_address)
      .in('outcome', ['flag_shown_abandoned', 'flag_dismissed'])
      .eq('reviewed', false)

    if (error) throw error

    return Response.json({ ok: true })
  } catch (err) {
    console.error('suspicious-signups review POST error:', err)
    return Response.json({ error: 'Failed to mark reviewed' }, { status: 500 })
  }
}
