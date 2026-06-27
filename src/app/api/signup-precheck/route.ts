import { NextRequest } from 'next/server'
import * as Sentry from '@sentry/nextjs'
import { createServiceClient } from '@/lib/supabase/server'

const SIGNUP_FLAG_THRESHOLD = 5

export async function POST(req: NextRequest) {
  try {
    const forwarded = req.headers.get('x-forwarded-for')
    const ip =
      (forwarded ? forwarded.split(',')[0].trim() : null) ||
      req.headers.get('x-real-ip') ||
      'unknown'
    const userAgent = req.headers.get('user-agent') ?? null
    let email: string | null = null
    try {
      const body = await req.json()
      if (typeof body?.email === 'string') email = body.email
    } catch {
      // ignore unparseable body
    }

    const bypassEnv = process.env.ADMIN_SIGNUP_BYPASS_IPS
    if (bypassEnv) {
      const bypassList = bypassEnv.split(',').map((s) => s.trim())
      if (bypassList.includes(ip)) {
        return Response.json({ ok: true, bypassed: true }, { status: 200 })
      }
    }

    const supabase = createServiceClient()

    // Check if this IP has exceeded the completed-signup threshold in the last 24h
    const since = new Date(Date.now() - 24 * 60 * 60 * 1000).toISOString()
    const { count } = await supabase
      .from('signup_attempts')
      .select('id', { count: 'exact', head: true })
      .eq('ip_address', ip)
      .eq('outcome', 'completed')
      .gte('attempted_at', since)

    const flagged = (count ?? 0) >= SIGNUP_FLAG_THRESHOLD

    const { data, error } = await supabase
      .from('signup_attempts')
      .insert({ ip_address: ip, email, user_agent: userAgent, outcome: 'pending' })
      .select('id')
      .single()

    if (error) throw error

    return Response.json({ ok: true, attemptId: data.id, flagged }, { status: 200 })
  } catch (err) {
    Sentry.captureException(err)
    return Response.json({ ok: false, error: 'precheck_failed' }, { status: 200 })
  }
}
