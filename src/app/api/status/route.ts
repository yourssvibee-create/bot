import { NextResponse } from 'next/server'
import { createClient } from '@supabase/supabase-js'

export const dynamic = 'force-dynamic'
export const runtime = 'nodejs'

type ServiceName = 'supabase' | 'stripe' | 'resend' | 'anthropic'
type ServiceStatus = 'ok' | 'degraded' | 'down'

type ServiceSummary = {
  service: ServiceName
  status: ServiceStatus
  response_time_ms: number | null
  checked_at: string | null
  uptime_24h: number  // percentage 0-100
  uptime_90d: number  // percentage 0-100
}

const SERVICES: ServiceName[] = ['supabase', 'stripe', 'resend', 'anthropic']

export async function GET() {
  // Public endpoint — uses anon-equivalent client via service-role server-side
  // (we exposed read access in RLS, so this is fine)
  const supabase = createClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.SUPABASE_SERVICE_ROLE_KEY!,
    { auth: { persistSession: false } }
  )

  const now = new Date()
  const last24h = new Date(now.getTime() - 24 * 60 * 60 * 1000).toISOString()
  const last90d = new Date(now.getTime() - 90 * 24 * 60 * 60 * 1000).toISOString()

  // Fetch ALL logs from last 90 days once, then process per service in JS
  // (single round-trip is cheaper than 4×3 separate queries)
  const { data: logs, error } = await supabase
    .from('service_health_log')
    .select('service, status, response_time_ms, checked_at')
    .gte('checked_at', last90d)
    .order('checked_at', { ascending: false })

  if (error) {
    return NextResponse.json(
      { error: 'Failed to load status', detail: error.message },
      { status: 500 }
    )
  }

  const summaries: ServiceSummary[] = SERVICES.map(svc => {
    const serviceLogs = (logs ?? []).filter(l => l.service === svc)

    // Latest entry
    const latest = serviceLogs[0]

    // 24h uptime calc
    const last24hLogs = serviceLogs.filter(l => l.checked_at >= last24h)
    const uptime24h = last24hLogs.length === 0
      ? 100
      : (last24hLogs.filter(l => l.status !== 'down').length / last24hLogs.length) * 100

    // 90d uptime calc (uses the full result set)
    const uptime90d = serviceLogs.length === 0
      ? 100
      : (serviceLogs.filter(l => l.status !== 'down').length / serviceLogs.length) * 100

    return {
      service: svc,
      status: (latest?.status as ServiceStatus) ?? 'ok',
      response_time_ms: latest?.response_time_ms ?? null,
      checked_at: latest?.checked_at ?? null,
      uptime_24h: Math.round(uptime24h * 10) / 10,
      uptime_90d: Math.round(uptime90d * 10) / 10,
    }
  })

  // Compute overall status
  const hasDown = summaries.some(s => s.status === 'down')
  const hasDegraded = summaries.some(s => s.status === 'degraded')
  const overallStatus: ServiceStatus = hasDown ? 'down' : hasDegraded ? 'degraded' : 'ok'

  return NextResponse.json({
    overallStatus,
    services: summaries,
    fetched_at: new Date().toISOString(),
  })
}
