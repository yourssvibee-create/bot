import { NextResponse } from 'next/server'
import * as Sentry from '@sentry/nextjs'
import { createClient } from '@/lib/supabase/server'

export const runtime = 'nodejs'
export const dynamic = 'force-dynamic'

const ADMIN_EMAIL = 'nishantaduttaa@gmail.com'

export async function GET() {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()
  if (!user) {
    return NextResponse.json({ error: 'Unauthorized' }, { status: 401 })
  }
  if (user.email !== ADMIN_EMAIL) {
    return NextResponse.json({ error: 'Forbidden' }, { status: 403 })
  }

  const err = new Error('Day 66 dogfood — admin-triggered test error, safe to ignore')
  const eventId = Sentry.captureException(err, {
    tags: { source: 'admin_test_trigger', day: '66' },
    level: 'error',
  })

  await Sentry.flush(3000)

  return NextResponse.json({
    ok: true,
    eventId,
    message: 'Test error captured and flushed to Sentry',
    triggeredAt: new Date().toISOString(),
  })
}
