import { NextResponse } from 'next/server'
import { createClient, createServiceClient } from '@/lib/supabase/server'
import { getBusinessContext } from '@/lib/business'
import { decryptToken } from '@/lib/crypto'

export const runtime = 'nodejs'

const READ_MASK = 'name,title,storefrontAddress,latlng,metadata,categories'

export async function POST() {
  const supabase = await createClient()
  const {
    data: { user },
  } = await supabase.auth.getUser()

  if (!user) {
    return NextResponse.json({ error: 'Unauthorized' }, { status: 401 })
  }

  const ctx = await getBusinessContext(supabase)
  if (!ctx || ctx.role !== 'owner') {
    return NextResponse.json({ error: 'Forbidden' }, { status: 403 })
  }

  const serviceClient = createServiceClient()

  const { data: business, error: businessError } = await serviceClient
    .from('businesses')
    .select('id, gbp_refresh_token, gbp_account_name, gbp_location_name')
    .eq('id', ctx.businessId)
    .single()

  if (businessError || !business) {
    return NextResponse.json({ error: 'not_found' }, { status: 404 })
  }

  const missing: string[] = []
  if (!business.gbp_refresh_token) missing.push('gbp_refresh_token')
  if (!business.gbp_account_name) missing.push('gbp_account_name')

  if (missing.length > 0) {
    return NextResponse.json(
      { error: 'not_connected', missing },
      { status: 400 }
    )
  }

  let refreshToken: string
  try {
    refreshToken = decryptToken(business.gbp_refresh_token as string)
  } catch (err) {
    console.error('GBP location-meta: token decrypt failed:', err)
    return NextResponse.json({ error: 'token_decrypt_failed' }, { status: 500 })
  }

  const clientId = process.env.GOOGLE_GBP_CLIENT_ID
  const clientSecret = process.env.GOOGLE_GBP_CLIENT_SECRET
  if (!clientId || !clientSecret) {
    console.error('GBP location-meta: GOOGLE_GBP_CLIENT_ID/SECRET not configured')
    return NextResponse.json({ error: 'token_refresh_failed' }, { status: 502 })
  }

  const tokenRes = await fetch('https://oauth2.googleapis.com/token', {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({
      client_id: clientId,
      client_secret: clientSecret,
      refresh_token: refreshToken,
      grant_type: 'refresh_token',
    }),
  })

  if (!tokenRes.ok) {
    const errBody = await tokenRes.text()
    console.error('GBP location-meta: token refresh failed:', tokenRes.status, errBody)
    return NextResponse.json({ error: 'token_refresh_failed' }, { status: 502 })
  }

  const tokenData = (await tokenRes.json()) as { access_token?: string }
  const accessToken = tokenData.access_token

  if (!accessToken) {
    console.error('GBP location-meta: token refresh succeeded but no access_token was returned')
    return NextResponse.json({ error: 'token_refresh_failed' }, { status: 502 })
  }

  const wasMissingLocation = !business.gbp_location_name
  let locationName: string

  if (wasMissingLocation) {
    const locationsRes = await fetch(
      `https://mybusinessbusinessinformation.googleapis.com/v1/${business.gbp_account_name}/locations?readMask=name,title`,
      { headers: { Authorization: `Bearer ${accessToken}` } }
    )
    const locationsData = await locationsRes.json().catch(() => ({}))
    const locations = Array.isArray(locationsData?.locations) ? locationsData.locations : []

    if (!locationsRes.ok || locations.length === 0) {
      return NextResponse.json({ ok: false, reason: 'no_location_found' }, { status: 200 })
    }

    locationName = locations[0]?.name as string

    const { error: locationPersistError } = await serviceClient
      .from('businesses')
      .update({
        gbp_location_name: locationName,
        gbp_connected_at: new Date().toISOString(),
      })
      .eq('id', ctx.businessId)

    if (locationPersistError) {
      console.error('GBP location-meta: failed to persist recovered location:', locationPersistError)
    }
  } else {
    locationName = business.gbp_location_name as string
  }

  const locationRes = await fetch(
    `https://mybusinessbusinessinformation.googleapis.com/v1/${locationName}?readMask=${READ_MASK}`,
    { headers: { Authorization: `Bearer ${accessToken}` } }
  )

  const googleResponse = await locationRes.json()

  const persisted: Record<string, boolean> = {
    gbp_latitude: false,
    gbp_longitude: false,
    gbp_place_id: false,
    gbp_maps_uri: false,
    gbp_new_review_uri: false,
    gbp_primary_category: false,
  }

  if (locationRes.ok) {
    const updateFields: Record<string, unknown> = {}

    const latitude = googleResponse?.latlng?.latitude
    const longitude = googleResponse?.latlng?.longitude
    const placeId = googleResponse?.metadata?.placeId
    const mapsUri = googleResponse?.metadata?.mapsUri
    const newReviewUri = googleResponse?.metadata?.newReviewUri
    const primaryCategory = googleResponse?.categories?.primaryCategory?.displayName

    if (typeof latitude === 'number') {
      updateFields.gbp_latitude = latitude
      persisted.gbp_latitude = true
    }
    if (typeof longitude === 'number') {
      updateFields.gbp_longitude = longitude
      persisted.gbp_longitude = true
    }
    if (typeof placeId === 'string') {
      updateFields.gbp_place_id = placeId
      persisted.gbp_place_id = true
    }
    if (typeof mapsUri === 'string') {
      updateFields.gbp_maps_uri = mapsUri
      persisted.gbp_maps_uri = true
    }
    if (typeof newReviewUri === 'string') {
      updateFields.gbp_new_review_uri = newReviewUri
      persisted.gbp_new_review_uri = true
    }
    if (typeof primaryCategory === 'string') {
      updateFields.gbp_primary_category = primaryCategory
      persisted.gbp_primary_category = true
    }

    if (Object.keys(updateFields).length > 0) {
      const { error: persistError } = await serviceClient
        .from('businesses')
        .update(updateFields)
        .eq('id', ctx.businessId)

      if (persistError) {
        console.error('GBP location-meta: failed to persist location fields:', persistError)
      }
    }
  }

  return NextResponse.json({
    ok: true,
    reason: wasMissingLocation ? 'recovered' : 'refreshed',
    persisted,
  })
}
