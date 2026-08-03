import { NextResponse } from 'next/server'
import { createClient, createServiceClient } from '@/lib/supabase/server'
import { getBusinessContext } from '@/lib/business'

export const runtime = 'nodejs'

type InsightRow = {
  status: string
  theme: string | null
  detail: string | null
  sample_size: number
  computed_at: string
}

export async function GET() {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()
  if (!user) return NextResponse.json({ error: 'Unauthorized' }, { status: 401 })

  const ctx = await getBusinessContext(supabase)
  if (!ctx || ctx.role !== 'owner') {
    return NextResponse.json({ error: 'forbidden' }, { status: 403 })
  }

  const serviceClient = createServiceClient()

  const { data: business, error: businessError } = await serviceClient
    .from('businesses')
    .select('subscription_tier')
    .eq('id', ctx.businessId)
    .single()

  if (businessError || !business) {
    return NextResponse.json({ error: 'not_found' }, { status: 404 })
  }

  if (business.subscription_tier !== 'chad' && business.subscription_tier !== 'gigachad') {
    return NextResponse.json({ error: 'noob_upgrade_required' }, { status: 403 })
  }

  const { data: rows, error: rowsError } = await serviceClient
    .from('dashboard_insights')
    .select('kind, status, theme, detail, sample_size, computed_at')
    .eq('business_id', ctx.businessId)
    .in('kind', ['complaint', 'strength'])

  if (rowsError) {
    console.error('insights GET: failed to fetch insights:', rowsError)
    return NextResponse.json({ error: 'fetch_failed' }, { status: 500 })
  }

  const byKind = new Map((rows ?? []).map((r) => [r.kind as string, r]))

  function toInsight(row: Record<string, unknown> | undefined): InsightRow | null {
    if (!row) return null
    return {
      status: row.status as string,
      theme: row.theme as string | null,
      detail: row.detail as string | null,
      sample_size: row.sample_size as number,
      computed_at: row.computed_at as string,
    }
  }

  return NextResponse.json({
    complaint: toInsight(byKind.get('complaint')),
    strength: toInsight(byKind.get('strength')),
  })
}
