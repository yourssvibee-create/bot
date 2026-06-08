import { NextResponse } from 'next/server'
import { createClient as createServerClient } from '@/lib/supabase/server'
import { createClient } from '@supabase/supabase-js'

export const dynamic = 'force-dynamic'
export const runtime = 'nodejs'

const ALLOWED_SERVICES = new Set(['supabase', 'stripe', 'resend', 'anthropic'])
const ALLOWED_STATUSES = new Set(['ok', 'degraded', 'down'])

export async function GET(request: Request) {
  // Admin gate — verbatim copy of src/app/api/admin/revenue/route.ts pattern
  const supabase = await createServerClient()
  const { data: { user } } = await supabase.auth.getUser()
  if (!user || user.email !== 'nishantaduttaa@gmail.com') {
    return NextResponse.json({ error: 'Forbidden' }, { status: 403 })
  }

  const { searchParams } = new URL(request.url)
  const limitParam = searchParams.get('limit')
  const serviceParam = searchParams.get('service')
  const statusParam = searchParams.get('status')
  const sinceParam = searchParams.get('since')

  if (serviceParam && !ALLOWED_SERVICES.has(serviceParam)) {
    return NextResponse.json({ error: 'Invalid service' }, { status: 400 })
  }

  if (statusParam && !ALLOWED_STATUSES.has(statusParam)) {
    return NextResponse.json({ error: 'Invalid status' }, { status: 400 })
  }

  if (sinceParam && isNaN(new Date(sinceParam).getTime())) {
    return NextResponse.json({ error: 'Invalid since' }, { status: 400 })
  }

  const parsedLimit = parseInt(limitParam ?? '', 10)
  const limit = isNaN(parsedLimit) ? 50 : Math.min(Math.max(parsedLimit, 1), 200)

  // Service-role client — RLS on service_health_log has zero policies
  const db = createClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.SUPABASE_SERVICE_ROLE_KEY!,
    { auth: { persistSession: false } }
  )

  try {
    let query = db
      .from('service_health_log')
      .select('id, service, status, response_time_ms, error_message, checked_at')

    if (serviceParam) query = query.eq('service', serviceParam)
    if (statusParam) query = query.eq('status', statusParam)
    if (sinceParam) query = query.gt('checked_at', sinceParam)

    const { data, error } = await query
      .order('checked_at', { ascending: false })
      .limit(limit)

    if (error) {
      console.error('[admin/health-logs] Query error:', error.message)
      return NextResponse.json({ error: 'Failed to fetch health logs' }, { status: 500 })
    }

    const logs = data ?? []
    return NextResponse.json({
      logs,
      count: logs.length,
      filters: {
        limit,
        service: serviceParam ?? null,
        status: statusParam ?? null,
        since: sinceParam ?? null,
      },
      fetchedAt: new Date().toISOString(),
    })
  } catch (err) {
    console.error('[admin/health-logs] Unexpected error:', err)
    return NextResponse.json({ error: 'Failed to fetch health logs' }, { status: 500 })
  }
}
