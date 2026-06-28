import { NextResponse } from 'next/server'
import { createServiceClient } from '@/lib/supabase/server'
import Stripe from 'stripe'
import { Resend } from 'resend'
import Anthropic from '@anthropic-ai/sdk'

export const runtime = 'nodejs'
export const dynamic = 'force-dynamic'

type ServiceName = 'supabase' | 'stripe' | 'resend' | 'anthropic'
type ServiceStatus = 'ok' | 'degraded' | 'down'

type ServiceResult = {
  service: ServiceName
  status: ServiceStatus
  response_time_ms: number | null
  error_message: string | null
}

async function runCheck(
  service: ServiceName,
  fn: () => Promise<void>
): Promise<ServiceResult> {
  const start = Date.now()
  try {
    await fn()
    return {
      service,
      status: 'ok',
      response_time_ms: Date.now() - start,
      error_message: null,
    }
  } catch (err) {
    return {
      service,
      status: 'down',
      response_time_ms: Date.now() - start,
      error_message: err instanceof Error ? err.message : 'Unknown error',
    }
  }
}

async function checkSupabase(): Promise<void> {
  const supabase = createServiceClient()
  const { error } = await supabase.from('businesses').select('id').limit(1)
  if (error) throw new Error(error.message)
}

async function checkStripe(): Promise<void> {
  const apiKey = process.env.STRIPE_SECRET_KEY
  if (!apiKey) throw new Error('STRIPE_SECRET_KEY not set')
  const stripe = new Stripe(apiKey)
  await stripe.balance.retrieve()
}

async function checkResend(): Promise<void> {
  const apiKey = process.env.RESEND_API_KEY
  if (!apiKey) throw new Error('RESEND_API_KEY not set')
  const resend = new Resend(apiKey)
  const { error } = await resend.domains.list()
  if (error) throw new Error(error.message ?? 'Resend domains.list failed')
}

async function checkAnthropic(): Promise<void> {
  const apiKey = process.env.ANTHROPIC_API_KEY
  if (!apiKey) throw new Error('ANTHROPIC_API_KEY not set')
  const anthropic = new Anthropic({ apiKey })
  await anthropic.models.list({ limit: 1 })
}

export async function GET() {
  const results = await Promise.all([
    runCheck('supabase', checkSupabase),
    runCheck('stripe', checkStripe),
    runCheck('resend', checkResend),
    runCheck('anthropic', checkAnthropic),
  ])

  // Log to service_health_log via service-role client (bypasses RLS)
  try {
    const serviceClient = createServiceClient()
    const { error: insertError } = await serviceClient
      .from('service_health_log')
      .insert(results)
    if (insertError) {
      console.error('[api/health] Failed to write log:', insertError.message)
      // Don't fail the response — UptimeRobot still needs to know service status
    }
  } catch (err) {
    console.error('[api/health] Log write threw:', err)
  }

  const hasDown = results.some(r => r.status === 'down')
  const overallStatus: ServiceStatus = hasDown ? 'down' : 'ok'

  const servicesMap = results.reduce((acc, r) => {
    acc[r.service] = {
      status: r.status,
      response_time_ms: r.response_time_ms,
      error_message: r.error_message,
    }
    return acc
  }, {} as Record<ServiceName, Omit<ServiceResult, 'service'>>)

  return NextResponse.json(
    {
      status: overallStatus,
      services: servicesMap,
      checked_at: new Date().toISOString(),
    },
    { status: hasDown ? 503 : 200 }
  )
}
