import { NextRequest, NextResponse } from 'next/server'
import { createClient, createServiceClient } from '@/lib/supabase/server'
import { getBusinessContext } from '@/lib/business'
import { decryptToken } from '@/lib/crypto'

export const runtime = 'nodejs'

const GBP_V4_BASE = 'https://mybusiness.googleapis.com/v4'
const MAX_PAGES = 10
const PAGE_SIZE = 50
const UPSERT_CHUNK_SIZE = 100

const STAR_TO_INT: Record<string, number> = {
  ONE: 1,
  TWO: 2,
  THREE: 3,
  FOUR: 4,
  FIVE: 5,
}

type GoogleReviewer = {
  displayName?: string
  profilePhotoUrl?: string
}

type GoogleReview = {
  reviewId?: string
  reviewer?: GoogleReviewer
  starRating?: string
  comment?: string
  createTime?: string
  updateTime?: string
  reviewReply?: {
    comment?: string
    updateTime?: string
  } | null
}

type GoogleReviewsPage = {
  reviews?: GoogleReview[]
  nextPageToken?: string
}

export async function POST(request: NextRequest) {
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
    .select('id, gbp_refresh_token, gbp_account_name, gbp_location_name, user_id')
    .eq('id', ctx.businessId)
    .single()

  if (businessError || !business) {
    return NextResponse.json({ error: 'not_found' }, { status: 404 })
  }

  if (!business.gbp_refresh_token || !business.gbp_account_name || !business.gbp_location_name) {
    return NextResponse.json({ error: 'not_connected' }, { status: 409 })
  }

  let refreshToken: string
  try {
    refreshToken = decryptToken(business.gbp_refresh_token as string)
  } catch (err) {
    console.error('GBP sync: token decrypt failed:', err)
    return NextResponse.json({ error: 'token_decrypt_failed' }, { status: 500 })
  }

  const clientId = process.env.GOOGLE_GBP_CLIENT_ID
  const clientSecret = process.env.GOOGLE_GBP_CLIENT_SECRET
  if (!clientId || !clientSecret) {
    console.error('GBP sync: GOOGLE_GBP_CLIENT_ID/SECRET not configured')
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
    console.error('GBP sync: token refresh failed:', tokenRes.status, errBody)
    return NextResponse.json({ error: 'token_refresh_failed' }, { status: 502 })
  }

  const tokenData = (await tokenRes.json()) as { access_token?: string }
  const accessToken = tokenData.access_token

  if (!accessToken) {
    console.error('GBP sync: token refresh succeeded but no access_token was returned')
    return NextResponse.json({ error: 'token_refresh_failed' }, { status: 502 })
  }

  const accountName = business.gbp_account_name as string
  const locationName = business.gbp_location_name as string

  const googleReviews: GoogleReview[] = []
  let pageToken: string | undefined
  let pages = 0

  while (pages < MAX_PAGES) {
    const url = new URL(`${GBP_V4_BASE}/${accountName}/${locationName}/reviews`)
    url.searchParams.set('pageSize', String(PAGE_SIZE))
    if (pageToken) url.searchParams.set('pageToken', pageToken)

    const reviewsRes = await fetch(url.toString(), {
      headers: { Authorization: `Bearer ${accessToken}` },
    })

    pages += 1

    if (!reviewsRes.ok) {
      const errBody = await reviewsRes.text()
      console.error('GBP sync: reviews page fetch failed:', reviewsRes.status, errBody)
      break
    }

    const data = (await reviewsRes.json()) as GoogleReviewsPage
    const pageReviews = Array.isArray(data.reviews) ? data.reviews : []
    googleReviews.push(...pageReviews)

    if (!data.nextPageToken) break
    pageToken = data.nextPageToken
  }

  const fetched = googleReviews.length
  let skipped = 0
  const rows: Record<string, unknown>[] = []

  for (const review of googleReviews) {
    if (!review.reviewId) {
      skipped++
      continue
    }

    const rating = review.starRating ? STAR_TO_INT[review.starRating] : undefined
    if (!rating) {
      skipped++
      continue
    }

    if (!review.createTime) {
      skipped++
      continue
    }

    rows.push({
      user_id: business.user_id,
      business_id: ctx.businessId,
      platform: 'google',
      reviewer_name: review.reviewer?.displayName ?? 'Anonymous',
      reviewer_avatar_url: review.reviewer?.profilePhotoUrl ?? null,
      rating,
      review_text: review.comment ?? null,
      review_date: review.createTime,
      is_replied: review.reviewReply != null,
      external_review_id: review.reviewId,
      raw_data: review,
    })
  }

  let upserted = 0
  for (let i = 0; i < rows.length; i += UPSERT_CHUNK_SIZE) {
    const chunk = rows.slice(i, i + UPSERT_CHUNK_SIZE)
    const { error: upsertError } = await serviceClient
      .from('reviews')
      .upsert(chunk, { onConflict: 'business_id,external_review_id' })

    if (upsertError) {
      console.error('GBP sync: upsert chunk failed:', upsertError)
      continue
    }
    upserted += chunk.length
  }

  console.log('GBP sync summary:', { businessId: ctx.businessId, fetched, upserted, skipped })

  return NextResponse.json({ success: true, fetched, upserted, skipped })
}
