import { NextRequest, NextResponse } from 'next/server'
import { createClient, createServiceClient } from '@/lib/supabase/server'
import { getBusinessContext } from '@/lib/business'
import { encryptToken } from '@/lib/crypto'

export const runtime = 'nodejs'

const GBP_CALLBACK_URI = 'https://ominvo.com/api/gbp/callback'
const STATE_COOKIE = 'gbp_oauth_state'

function redirectWithReason(origin: string, reason: string): NextResponse {
  const response = NextResponse.redirect(`${origin}/reviews?gbp=${reason}`)
  response.cookies.delete(STATE_COOKIE)
  return response
}

export async function GET(request: NextRequest) {
  const { origin, searchParams } = new URL(request.url)
  const code = searchParams.get('code')
  const state = searchParams.get('state')
  const error = searchParams.get('error')

  if (error) {
    console.error('GBP callback: Google returned error param:', error)
    return redirectWithReason(origin, 'denied')
  }

  if (!code || !state) {
    console.error('GBP callback: missing code or state')
    return redirectWithReason(origin, 'bad_request')
  }

  const stateCookie = request.cookies.get(STATE_COOKIE)?.value
  if (!stateCookie) {
    console.error('GBP callback: gbp_oauth_state cookie missing')
    return redirectWithReason(origin, 'state_missing')
  }

  const [nonce, businessIdFromCookie] = stateCookie.split(':')
  if (nonce !== state) {
    console.error('GBP callback: state nonce mismatch')
    return redirectWithReason(origin, 'state_mismatch')
  }

  const supabase = await createClient()
  const {
    data: { user },
  } = await supabase.auth.getUser()

  if (!user) {
    console.error('GBP callback: no authenticated session')
    return redirectWithReason(origin, 'unauthenticated')
  }

  // Ownership is re-derived from the session, not trusted from the cookie.
  const ctx = await getBusinessContext(supabase)
  if (!ctx || ctx.role !== 'owner' || ctx.businessId !== businessIdFromCookie) {
    console.error('GBP callback: caller is not the owner of the business from state')
    return redirectWithReason(origin, 'forbidden')
  }

  const businessId = ctx.businessId

  const clientId = process.env.GOOGLE_GBP_CLIENT_ID
  const clientSecret = process.env.GOOGLE_GBP_CLIENT_SECRET
  if (!clientId || !clientSecret) {
    console.error('GBP callback: GOOGLE_GBP_CLIENT_ID/SECRET not configured')
    return redirectWithReason(origin, 'token_exchange_failed')
  }

  const tokenRes = await fetch('https://oauth2.googleapis.com/token', {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({
      code,
      client_id: clientId,
      client_secret: clientSecret,
      redirect_uri: GBP_CALLBACK_URI,
      grant_type: 'authorization_code',
    }),
  })

  if (!tokenRes.ok) {
    const errBody = await tokenRes.text()
    console.error('GBP callback: token exchange failed:', tokenRes.status, errBody)
    return redirectWithReason(origin, 'token_exchange_failed')
  }

  const tokenData = (await tokenRes.json()) as {
    access_token?: string
    refresh_token?: string
  }

  if (!tokenData.refresh_token) {
    console.error('GBP callback: token exchange succeeded but no refresh_token was returned')
    return redirectWithReason(origin, 'no_refresh_token')
  }

  const accessToken = tokenData.access_token
  const refreshToken = tokenData.refresh_token

  let accountName: string | null = null
  let locationName: string | null = null
  let connectedNoAccount = false
  let connectedNoLocation = false

  try {
    const accountsRes = await fetch(
      'https://mybusinessaccountmanagement.googleapis.com/v1/accounts',
      { headers: { Authorization: `Bearer ${accessToken}` } }
    )
    const accountsData = await accountsRes.json()
    console.log('GBP accounts response:', JSON.stringify(accountsData))

    const accounts = Array.isArray(accountsData?.accounts) ? accountsData.accounts : []
    if (!accountsRes.ok || accounts.length === 0) {
      connectedNoAccount = true
    } else {
      accountName = accounts[0]?.name ?? null

      if (accountName) {
        const locationsRes = await fetch(
          `https://mybusinessbusinessinformation.googleapis.com/v1/${accountName}/locations?readMask=name,title`,
          { headers: { Authorization: `Bearer ${accessToken}` } }
        )
        const locationsData = await locationsRes.json()
        console.log('GBP locations response:', JSON.stringify(locationsData))

        if (!locationsRes.ok) {
          console.error('GBP callback: locations list failed:', locationsRes.status, JSON.stringify(locationsData))
          connectedNoLocation = true
        } else {
          const locations = Array.isArray(locationsData?.locations) ? locationsData.locations : []
          console.log('GBP locations count:', locations.length)
          if (locations.length === 0) {
            connectedNoLocation = true
          } else {
            locationName = locations[0]?.name ?? null
          }
        }
      }
    }
  } catch (err) {
    console.error('GBP callback: account/location lookup threw:', err)
    connectedNoAccount = true
  }

  const locationMeta: Record<string, unknown> = {}

  if (locationName) {
    try {
      const locationRes = await fetch(
        `https://mybusinessbusinessinformation.googleapis.com/v1/${locationName}?readMask=name,title,storefrontAddress,latlng,metadata,categories`,
        { headers: { Authorization: `Bearer ${accessToken}` } }
      )

      if (locationRes.ok) {
        const locationData = await locationRes.json()

        const latitude = locationData?.latlng?.latitude
        const longitude = locationData?.latlng?.longitude
        const placeId = locationData?.metadata?.placeId
        const mapsUri = locationData?.metadata?.mapsUri
        const newReviewUri = locationData?.metadata?.newReviewUri
        const primaryCategory = locationData?.categories?.primaryCategory?.displayName

        if (typeof latitude === 'number') locationMeta.gbp_latitude = latitude
        if (typeof longitude === 'number') locationMeta.gbp_longitude = longitude
        if (typeof placeId === 'string') locationMeta.gbp_place_id = placeId
        if (typeof mapsUri === 'string') locationMeta.gbp_maps_uri = mapsUri
        if (typeof newReviewUri === 'string') locationMeta.gbp_new_review_uri = newReviewUri
        if (typeof primaryCategory === 'string') locationMeta.gbp_primary_category = primaryCategory
      } else {
        console.error('GBP callback: location detail fetch failed:', locationRes.status)
      }
    } catch (err) {
      console.error('GBP callback: location detail fetch threw:', err)
    }
  }

  const serviceClient = createServiceClient()
  const { error: updateError } = await serviceClient
    .from('businesses')
    .update({
      gbp_refresh_token: encryptToken(refreshToken),
      gbp_account_name: accountName,
      gbp_location_name: locationName,
      gbp_connected_at: locationName ? new Date().toISOString() : null,
      ...locationMeta,
    })
    .eq('id', businessId)

  if (updateError) {
    console.error('GBP callback: failed to save connection:', updateError)
    return redirectWithReason(origin, 'save_failed')
  }

  const reason = connectedNoAccount
    ? 'connected_no_account'
    : (connectedNoLocation || !locationName)
      ? 'connected_no_location'
      : 'connected'

  return redirectWithReason(origin, reason)
}
