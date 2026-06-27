import { NextRequest } from 'next/server'
import * as Sentry from '@sentry/nextjs'
import { createServiceClient } from '@/lib/supabase/server'

const VALID_OUTCOMES = ['flag_dismissed', 'flag_shown_abandoned'] as const
type DismissOutcome = typeof VALID_OUTCOMES[number]

export async function POST(req: NextRequest) {
  try {
    const body = await req.json()
    const { attemptId, outcome } = body ?? {}

    if (typeof attemptId !== 'string' || !attemptId) {
      return Response.json({ ok: false, error: 'invalid_input' }, { status: 200 })
    }
    if (!VALID_OUTCOMES.includes(outcome as DismissOutcome)) {
      return Response.json({ ok: false, error: 'invalid_outcome' }, { status: 200 })
    }

    const supabase = createServiceClient()
    await supabase
      .from('signup_attempts')
      .update({ outcome })
      .eq('id', attemptId)

    return Response.json({ ok: true }, { status: 200 })
  } catch (err) {
    Sentry.captureException(err)
    return Response.json({ ok: false, error: 'dismiss_failed' }, { status: 200 })
  }
}
