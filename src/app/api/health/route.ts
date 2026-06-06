import { NextRequest, NextResponse } from 'next/server'
import { createClient } from '@supabase/supabase-js'
import Stripe from 'stripe'
import { Resend } from 'resend'
import Anthropic from '@anthropic-ai/sdk'

// Force dynamic — never cache health checks
export const dynamic = 'force-dynamic'
export const runtime = 'nodejs'

type ServiceName = 'supabase' | 'stripe' | 'resend' | 'anthropic'
type ServiceStatus = 'ok' | 'degraded' | 'down'

type ServiceResult = {
  service: ServiceName
  status: ServiceStatus
  response_time_ms: number
  error_message: string | null
}

// Thresholds: anything slower than DEGRADED_MS but still successful = degraded
const DEGRADED_MS = 2000

/**
 * Wraps a check function, measures time, catches errors, and normalizes to a ServiceResult.
 */
async function runCheck(
  service: ServiceName,
  fn: () => Promise<void>
): Promise<ServiceResult> {
  const start = Date.now()
  try {
    await fn()
    const elapsed = Date.now() - start
    return {
      service,
      status: elapsed > DEGRADED_MS ? 'degraded' : 'ok',
      response_time_ms: elapsed,
      error_message: null,
    }
  } catch (err) {
    const elapsed = Date.now() - start
    const msg = err instanceof Error ? err.message : String(err)
    return {
      service,
      status: 'down',
      response_time_ms: elapsed,
      error_message: msg.slice(0, 500), // cap for DB sanity
    }
  }
}

async function checkSupabase(): Promise<void> {
  // Service-role client so this works without an authenticated user
  const supabase = createClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.SUPABASE_SERVICE_ROLE_KEY!,
    { auth: { persistSession: false } }
  )
  // Cheap query that proves both auth + connection + table access
  const { error } = await supabase
    .from('service_health_log')
    .select('id', { count: 'exact', head: true })
    .limit(1)
  if (error) throw new Error(`Supabase: ${error.message}`)
}

async function checkStripe(): Promise<void> {
  const stripe = new Stripe(process.env.STRIPE_SECRET_KEY!, {
    apiVersion: '2026-04-22.dahlia',
  })
  // balance.retrieve is the lightest authenticated call — no list pagination
  await stripe.balance.retrieve()
}

async function checkResend(): Promise<void> {
  const resend = new Resend(process.env.RESEND_API_KEY!)
  // domains.list is read-only and lightweight; proves API key is valid
  const { error } = await resend.domains.list()
  if (error) throw new Error(`Resend: ${error.message}`)
}

async function checkAnthropic(): Promise<void> {
  const anthropic = new Anthropic({ apiKey: process.env.ANTHROPIC_API_KEY! })
  // Use models.list — read-only, no token cost, proves key validity
  // If this gets deprecated, switch to a 1-token messages.create call
  await anthropic.models.list({ limit: 1 })
}

export async function GET(req: NextRequest) {
  // Auth gate: only requests with the right token can trigger a log write
  const token = req.headers.get('x-ominvo-monitor-token')
  const expected = process.env.OMINVO_MONITOR_TOKEN
  if (!expected || token !== expected) {
    return NextResponse.json({ error: 'Unauthorized' }, { status: 401 })
  }

  // Run all checks in parallel
  const results = await Promise.all([
    runCheck('supabase', checkSupabase),
    runCheck('stripe', checkStripe),
    runCheck('resend', checkResend),
    runCheck('anthropic', checkAnthropic),
  ])

  // Write all 4 results to the log in a single batch insert
  try {
    const supabase = createClient(
      process.env.NEXT_PUBLIC_SUPABASE_URL!,
      process.env.SUPABASE_SERVICE_ROLE_KEY!,
      { auth: { persistSession: false } }
    )
    const { error: insertError } = await supabase
      .from('service_health_log')
      .insert(results)
    if (insertError) {
      console.error('[api/health] Failed to write log:', insertError.message)
      // Don't fail the response — the monitor still needs to know the live status
    }
  } catch (err) {
    console.error('[api/health] Log write threw:', err)
  }

  // Compute overall status — worst-case wins
  const hasDown = results.some(r => r.status === 'down')
  const hasDegraded = results.some(r => r.status === 'degraded')
  const overallStatus: ServiceStatus = hasDown ? 'down' : hasDegraded ? 'degraded' : 'ok'

  // Return 200 with details when ok/degraded, 503 when something is down
  // (UptimeRobot will alert on non-200, which is exactly what we want)
  const httpStatus = hasDown ? 503 : 200

  return NextResponse.json(
    {
      overallStatus,
      services: results.reduce((acc, r) => {
        acc[r.service] = {
          status: r.status,
          response_time_ms: r.response_time_ms,
          error_message: r.error_message,
        }
        return acc
      }, {} as Record<ServiceName, Omit<ServiceResult, 'service'>>),
      checked_at: new Date().toISOString(),
    },
    { status: httpStatus }
  )
}
