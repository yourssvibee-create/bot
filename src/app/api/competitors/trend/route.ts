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

  // Second, independent query for velocity — does not reuse `snapshots` above,
  // which filters out null ratings and would drop valid review_count history.
  const { data: velSnaps, error: velErr } = await serviceClient
    .from('competitor_snapshots')
    .select('competitor_id, review_count, captured_at')
    .eq('business_id', ctx.businessId)
    .not('review_count', 'is', null)
    .order('captured_at', { ascending: true })

  if (velErr) {
    console.error('competitors trend: failed to fetch velocity snapshots:', velErr)
  }

  const byCompetitor = new Map<string, { count: number; at: string }[]>()
  for (const row of velSnaps ?? []) {
    const competitorId = row.competitor_id as string
    const entries = byCompetitor.get(competitorId) ?? []
    entries.push({ count: row.review_count as number, at: row.captured_at as string })
    byCompetitor.set(competitorId, entries)
  }

  const velocities: Record<string, { perWeek: number | null; snapshotCount: number; since: string | null }> = {}
  for (const [competitorId, entries] of byCompetitor.entries()) {
    const snapshotCount = entries.length
    const since = snapshotCount > 0 ? entries[0].at.slice(0, 10) : null

    let perWeek: number | null = null
    if (snapshotCount >= 2) {
      const oldest = entries[0]
      const newest = entries[entries.length - 1]
      const weeks = (new Date(newest.at).getTime() - new Date(oldest.at).getTime()) / (7 * 24 * 3600 * 1000)
      if (weeks > 0) {
        const deltaReviews = newest.count - oldest.count
        const rawPerWeek = deltaReviews / weeks
        perWeek = Math.round(Math.max(rawPerWeek, 0) * 10) / 10
      }
    }

    velocities[competitorId] = { perWeek, snapshotCount, since }
  }

  return NextResponse.json({ points, selfRating, velocities })
}
