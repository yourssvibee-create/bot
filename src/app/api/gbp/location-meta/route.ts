import { NextResponse } from 'next/server'
import { createClient, createServiceClient } from '@/lib/supabase/server'
import { getBusinessContext } from '@/lib/business'
import { decryptToken } from '@/lib/crypto'

export const runtime = 'nodejs'

const READ_MASK = 'name,title,storefrontAddress,latlng,metadata'

export async function GET() {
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
  if (!business.gbp_location_name) missing.push('gbp_location_name')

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

  const locationName = business.gbp_location_name as string

  const locationRes = await fetch(
    `https://mybusinessbusinessinformation.googleapis.com/v1/${locationName}?readMask=${READ_MASK}`,
    { headers: { Authorization: `Bearer ${accessToken}` } }
  )

  const googleResponse = await locationRes.json()

  return NextResponse.json({
    ok: locationRes.ok,
    status: locationRes.status,
    requestedReadMask: READ_MASK,
    googleResponse,
  })
}
