import { NextRequest, NextResponse } from 'next/server'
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

  const { data: rows, error: rowsError } = await serviceClient
    .from('competitors')
    .select('id, place_id')
    .eq('business_id', ctx.businessId)

  if (rowsError) {
    console.error('competitors GET: failed to fetch competitors:', rowsError)
    return NextResponse.json({ error: 'fetch_failed' }, { status: 500 })
  }

  const competitorRows = rows ?? []
  const selfPlaceId = business.gbp_place_id as string | null

  if (competitorRows.length === 0 && !selfPlaceId) {
    return NextResponse.json({ competitors: [], self: null })
  }

  const idsToFetch = [
    ...(selfPlaceId ? [selfPlaceId] : []),
    ...competitorRows.map((r) => r.place_id as string),
  ]

  const details = await getPlaceDetails(idsToFetch)
  const detailsByPlaceId = new Map(details.map((d) => [d.placeId, d]))

  const self = selfPlaceId
    ? detailsByPlaceId.get(selfPlaceId) ?? { placeId: selfPlaceId, name: null, rating: null, reviewCount: null }
    : null

  const competitors = competitorRows.map((row) => {
    const placeId = row.place_id as string
    const detail = detailsByPlaceId.get(placeId) ?? { placeId, name: null, rating: null, reviewCount: null }
    return {
      id: row.id as string,
      placeId: detail.placeId,
      name: detail.name,
      rating: detail.rating,
      reviewCount: detail.reviewCount,
    }
  })

  return NextResponse.json({ competitors, self })
}

const MAX_COMPETITORS = 5

export async function POST(req: NextRequest) {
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

  if (business.subscription_tier !== 'gigachad') {
    return NextResponse.json({ error: 'gigachad_required' }, { status: 403 })
  }

  const body = await req.json().catch(() => null)
  const placeId = body?.placeId

  if (typeof placeId !== 'string' || placeId.trim().length === 0) {
    return NextResponse.json({ error: 'invalid_place_id' }, { status: 400 })
  }

  const { count, error: countError } = await serviceClient
    .from('competitors')
    .select('id', { count: 'exact', head: true })
    .eq('business_id', ctx.businessId)

  if (countError) {
    console.error('competitors POST: failed to count existing competitors:', countError)
    return NextResponse.json({ error: 'fetch_failed' }, { status: 500 })
  }

  if ((count ?? 0) >= MAX_COMPETITORS) {
    return NextResponse.json({ error: 'limit_reached' }, { status: 400 })
  }

  const { data: inserted, error: insertError } = await serviceClient
    .from('competitors')
    .insert({
      business_id: ctx.businessId,
      place_id: placeId,
      added_by: user.id,
    })
    .select('id')
    .single()

  if (insertError) {
    if (insertError.code === '23505') {
      return NextResponse.json({ error: 'already_added' }, { status: 409 })
    }
    console.error('competitors POST: insert failed:', insertError)
    return NextResponse.json({ error: 'insert_failed' }, { status: 500 })
  }

  return NextResponse.json({ id: inserted.id as string })
}
