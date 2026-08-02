import { NextResponse } from 'next/server'
import { createClient, createServiceClient } from '@/lib/supabase/server'
import { getBusinessContext } from '@/lib/business'
import { getPlaceDetails } from '@/lib/places'

export const runtime = 'nodejs'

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
    .select('subscription_tier, gbp_place_id')
    .eq('id', ctx.businessId)
    .single()

  if (businessError || !business) {
    return NextResponse.json({ error: 'not_found' }, { status: 404 })
  }

  if (business.subscription_tier !== 'gigachad') {
    return NextResponse.json({ error: 'gigachad_required' }, { status: 403 })
  }

  const { data: snapshots, error: snapshotsError } = await serviceClient
    .from('competitor_snapshots')
    .select('competitor_id, rating, captured_at')
    .eq('business_id', ctx.businessId)
    .not('rating', 'is', null)
    .order('captured_at', { ascending: true })

  if (snapshotsError) {
    console.error('competitors trend: failed to fetch snapshots:', snapshotsError)
    return NextResponse.json({ error: 'fetch_failed' }, { status: 500 })
  }

  const byDay = new Map<string, number[]>()
  for (const row of snapshots ?? []) {
    const day = (row.captured_at as string).slice(0, 10)
    const ratings = byDay.get(day) ?? []
    ratings.push(row.rating as number)
    byDay.set(day, ratings)
  }

  const points = [...byDay.entries()]
    .sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0))
    .map(([date, ratings]) => ({
      date,
      avgRating: Math.round((ratings.reduce((sum, r) => sum + r, 0) / ratings.length) * 100) / 100,
    }))

  const selfPlaceId = business.gbp_place_id as string | null
  let selfRating: number | null = null
  if (selfPlaceId) {
    const details = await getPlaceDetails([selfPlaceId])
    selfRating = details[0]?.rating ?? null
  }

  return NextResponse.json({ points, selfRating })
}
