import { requireOwnerAnyTier } from '@/lib/auth/owner-check'
import { createServiceClient } from '@/lib/supabase/server'

const VALID_PREFERENCES = ['instant', 'daily', 'weekly'] as const
const VALID_DAYS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
const TIME_RE = /^\d{2}:\d{2}$/

export async function POST(req: Request) {
  const ownerCheck = await requireOwnerAnyTier()
  if (ownerCheck.error) {
    return Response.json({ error: ownerCheck.error.message }, { status: ownerCheck.error.status })
  }
  const { userId } = ownerCheck

  let body: { preference?: unknown; time?: unknown; day?: unknown }
  try {
    body = await req.json()
  } catch {
    return Response.json({ error: 'Invalid request body' }, { status: 400 })
  }

  if (!VALID_PREFERENCES.includes(body.preference as typeof VALID_PREFERENCES[number])) {
    return Response.json({ error: 'preference must be instant, daily, or weekly' }, { status: 400 })
  }

  const preference = body.preference as string
  const time = typeof body.time === 'string' ? body.time : '08:00'
  const day = typeof body.day === 'string' ? body.day : 'monday'

  if (!TIME_RE.test(time)) {
    return Response.json({ error: 'time must be HH:MM' }, { status: 400 })
  }

  if (!VALID_DAYS.includes(day)) {
    return Response.json({ error: 'day must be a lowercase day name' }, { status: 400 })
  }

  const db = createServiceClient()
  const { error } = await db
    .from('users')
    .update({
      email_digest_preference: preference,
      email_digest_time: time,
      email_digest_day: day,
    })
    .eq('id', userId)

  if (error) {
    console.error('digest-preference update error:', error)
    return Response.json({ error: 'Failed to update preference' }, { status: 500 })
  }

  return Response.json({ ok: true })
}
