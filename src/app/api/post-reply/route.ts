import { NextRequest, NextResponse } from 'next/server'
import levenshtein from 'fast-levenshtein'
import { createClient } from '@/lib/supabase/server'
import { getBusinessContext } from '@/lib/business'
import { decryptToken } from '@/lib/crypto'

const GBP_V4_BASE = 'https://mybusiness.googleapis.com/v4'

export async function POST(request: NextRequest) {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()
  if (!user) return NextResponse.json({ error: 'Unauthorized' }, { status: 401 })

  const ctx = await getBusinessContext(supabase)
  if (!ctx) {
    return NextResponse.json({ error: 'no_business' }, { status: 403 })
  }

  let ai_response_id: string, posted_text: string
  try {
    const body = await request.json()
    ai_response_id = body.ai_response_id
    posted_text = body.posted_text
    if (!ai_response_id || typeof posted_text !== 'string') {
      return NextResponse.json({ error: 'Missing required fields' }, { status: 400 })
    }
  } catch {
    return NextResponse.json({ error: 'Invalid request body' }, { status: 400 })
  }

  const { data: row, error: fetchError } = await supabase
    .from('ai_responses')
    .select('id, business_id, review_id, draft_text, status')
    .eq('id', ai_response_id)
    .single()

  if (fetchError || !row) {
    return NextResponse.json({ error: 'Response not found' }, { status: 404 })
  }

  // Ownership check: row must belong to the user's business
  if (row.business_id !== ctx.businessId) {
    return NextResponse.json({ error: 'Forbidden' }, { status: 403 })
  }

  if (row.status === 'posted') {
    return NextResponse.json({ already_posted: true }, { status: 200 })
  }

  const trimmedDraft = (row.draft_text as string).trim()
  const trimmedPosted = posted_text.trim()
  const userEdited = trimmedPosted !== trimmedDraft
  const editDistance = userEdited ? levenshtein.get(trimmedDraft, trimmedPosted) : null

  // ── Resolve the linked review's Google review id ──────────────────────
  let externalReviewId: string | null = null
  if (row.review_id) {
    const { data: reviewRow } = await supabase
      .from('reviews')
      .select('external_review_id')
      .eq('id', row.review_id)
      .single()
    externalReviewId = (reviewRow?.external_review_id as string | null) ?? null
  }

  if (!row.review_id || !externalReviewId) {
    return NextResponse.json(
      {
        error: 'no_google_review_id',
        message: 'This reply cannot be posted automatically because the review has not been synced from Google yet. Use Copy Reply and paste it into your Google Business Profile.',
        retryable: false,
      },
      { status: 400 }
    )
  }

  // ── Load the business's GBP connection ─────────────────────────────────
  const { data: business, error: businessError } = await supabase
    .from('businesses')
    .select('gbp_refresh_token, gbp_account_name, gbp_location_name')
    .eq('id', ctx.businessId)
    .single()

  if (
    businessError ||
    !business ||
    !business.gbp_refresh_token ||
    !business.gbp_account_name ||
    !business.gbp_location_name
  ) {
    return NextResponse.json(
      {
        error: 'gbp_not_connected',
        message: 'Connect your Google Business Profile in Settings before posting replies.',
        retryable: false,
      },
      { status: 409 }
    )
  }

  // ── Decrypt refresh token, exchange for a fresh access token ──────────
  let refreshToken: string
  try {
    refreshToken = decryptToken(business.gbp_refresh_token as string)
  } catch (err) {
    console.error('post-reply: token decrypt failed:', err)
    return NextResponse.json(
      {
        error: 'token_decrypt_failed',
        message: 'Something went wrong authenticating with Google. Try reconnecting your Google Business Profile in Settings.',
        retryable: false,
      },
      { status: 500 }
    )
  }

  const clientId = process.env.GOOGLE_GBP_CLIENT_ID
  const clientSecret = process.env.GOOGLE_GBP_CLIENT_SECRET
  if (!clientId || !clientSecret) {
    console.error('post-reply: GOOGLE_GBP_CLIENT_ID/SECRET not configured')
    return NextResponse.json(
      {
        error: 'token_refresh_failed',
        message: 'Could not authenticate with Google. Try reconnecting your Google Business Profile in Settings.',
        retryable: true,
      },
      { status: 502 }
    )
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
    console.error('post-reply: token refresh failed:', tokenRes.status, errBody)
    return NextResponse.json(
      {
        error: 'token_refresh_failed',
        message: 'Could not authenticate with Google. Try reconnecting your Google Business Profile in Settings.',
        retryable: true,
      },
      { status: 502 }
    )
  }

  const tokenData = (await tokenRes.json()) as { access_token?: string }
  const accessToken = tokenData.access_token

  if (!accessToken) {
    console.error('post-reply: token refresh succeeded but no access_token was returned')
    return NextResponse.json(
      {
        error: 'token_refresh_failed',
        message: 'Could not authenticate with Google. Try reconnecting your Google Business Profile in Settings.',
        retryable: true,
      },
      { status: 502 }
    )
  }

  // ── Post the reply to Google ───────────────────────────────────────────
  const accountName = business.gbp_account_name as string
  const locationName = business.gbp_location_name as string

  // reviewId shape is unverified — defensively normalise in case it ever
  // arrives as a full resource path rather than a bare id.
  const rawId = externalReviewId
  const reviewId = rawId.includes('/') ? rawId.split('/').pop()! : rawId

  const replyUrl = `${GBP_V4_BASE}/${accountName}/${locationName}/reviews/${reviewId}/reply`

  const googleRes = await fetch(replyUrl, {
    method: 'PUT',
    headers: {
      Authorization: `Bearer ${accessToken}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ comment: trimmedPosted }),
  })

  if (!googleRes.ok) {
    const errBody = await googleRes.text()
    console.error('post-reply: Google rejected the reply:', googleRes.status, errBody)
    return NextResponse.json(
      {
        error: 'google_rejected',
        message: `Google rejected the reply: ${googleRes.status}. Your draft is saved — you can copy it and post manually.`,
        retryable: true,
      },
      { status: 502 }
    )
  }

  // ── Google confirmed — now write to the database ──────────────────────
  const { error: updateError } = await supabase
    .from('ai_responses')
    .update({
      status: 'posted',
      posted_text: trimmedPosted,
      posted_at: new Date().toISOString(),
      user_edited: userEdited,
      edit_distance: editDistance,
    })
    .eq('id', ai_response_id)

  if (updateError) {
    console.error('Failed to update ai_response:', updateError)
    return NextResponse.json({ error: 'Failed to update response' }, { status: 500 })
  }

  // Best-effort: update the reviews table so UI filters work. Non-fatal if it fails.
  if (row.review_id) {
    const { error: reviewUpdateError } = await supabase
      .from('reviews')
      .update({ is_replied: true })
      .eq('id', row.review_id)
    if (reviewUpdateError) {
      console.error('Failed to update review replied status:', reviewUpdateError)
    }
  }

  return NextResponse.json({
    success: true,
    posted_to_google: true,
    user_edited: userEdited,
    edit_distance: editDistance,
  })
}
