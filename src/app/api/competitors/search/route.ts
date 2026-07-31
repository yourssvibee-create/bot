import { NextRequest, NextResponse } from 'next/server'
import { createClient, createServiceClient } from '@/lib/supabase/server'
import { getBusinessContext } from '@/lib/business'
import { searchPlaces } from '@/lib/places'

export const runtime = 'nodejs'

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
    .select('subscription_tier, gbp_latitude, gbp_longitude, gbp_place_id')
    .eq('id', ctx.businessId)
    .single()

  if (businessError || !business) {
    return NextResponse.json({ error: 'not_found' }, { status: 404 })
  }

  if (business.subscription_tier !== 'gigachad') {
    return NextResponse.json({ error: 'gigachad_required' }, { status: 403 })
  }

  const body = await req.json().catch(() => null)
  const query = body?.query

  if (typeof query !== 'string' || query.trim().length === 0) {
    return NextResponse.json({ error: 'invalid_query' }, { status: 400 })
  }

  const lat = business.gbp_latitude as number | null
  const lng = business.gbp_longitude as number | null

  if (lat == null || lng == null) {
    return NextResponse.json({ error: 'no_location' }, { status: 400 })
  }

  let places
  try {
    places = await searchPlaces(query, lat, lng)
  } catch (err) {
    console.error('competitors search: Google Places request failed:', err)
    return NextResponse.json({ error: 'places_unavailable' }, { status: 502 })
  }

  const { data: existingRows, error: existingError } = await serviceClient
    .from('competitors')
    .select('place_id')
    .eq('business_id', ctx.businessId)

  if (existingError) {
    console.error('competitors search: failed to fetch existing competitors:', existingError)
    return NextResponse.json({ error: 'fetch_failed' }, { status: 500 })
  }

  const excludedIds = new Set([
    ...(business.gbp_place_id ? [business.gbp_place_id as string] : []),
    ...(existingRows ?? []).map((r) => r.place_id as string),
  ])

  const results = places.filter((p) => !excludedIds.has(p.placeId))

  return NextResponse.json({ results })
}
