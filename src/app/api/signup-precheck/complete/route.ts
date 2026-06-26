import { NextRequest } from 'next/server'
import * as Sentry from '@sentry/nextjs'
import { createServiceClient } from '@/lib/supabase/server'

export async function POST(req: NextRequest) {
  try {
    const body = await req.json()
    const { attemptId, userId } = body ?? {}

    if (typeof attemptId !== 'string' || !attemptId || typeof userId !== 'string' || !userId) {
      return Response.json({ ok: false, error: 'invalid_input' }, { status: 200 })
    }

    const supabase = createServiceClient()

    const { data: membership } = await supabase
      .from('business_members')
      .select('business_id')
      .eq('user_id', userId)
      .eq('role', 'owner')
      .limit(1)
      .maybeSingle()

    await supabase
      .from('signup_attempts')
      .update({
        outcome: 'completed',
        business_id: membership?.business_id ?? null,
      })
      .eq('id', attemptId)

    return Response.json({ ok: true }, { status: 200 })
  } catch (err) {
    Sentry.captureException(err)
    return Response.json({ ok: false, error: 'complete_failed' }, { status: 200 })
  }
}
