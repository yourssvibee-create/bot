import { NextRequest } from 'next/server'
import * as Sentry from '@sentry/nextjs'
import { createServiceClient } from '@/lib/supabase/server'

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
    const { data, error } = await supabase
      .from('signup_attempts')
      .insert({ ip_address: ip, email, user_agent: userAgent, outcome: 'pending' })
      .select('id')
      .single()

    if (error) throw error

    return Response.json({ ok: true, attemptId: data.id }, { status: 200 })
  } catch (err) {
    Sentry.captureException(err)
    return Response.json({ ok: false, error: 'precheck_failed' }, { status: 200 })
  }
}
