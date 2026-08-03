import { NextResponse } from 'next/server'
import Anthropic, { RateLimitError } from '@anthropic-ai/sdk'
import { createClient, createServiceClient } from '@/lib/supabase/server'
import { getBusinessContext } from '@/lib/business'
import { buildInsightsPrompt } from '@/lib/prompts/insights'

export const runtime = 'nodejs'

const anthropic = new Anthropic({ apiKey: process.env.ANTHROPIC_API_KEY })

const REVIEW_FETCH_LIMIT = 40
const MIN_USABLE_REVIEWS = 5

type InsightFinding = {
  found: boolean
  theme: string | null
  detail: string | null
  sample_size: number
}

type InsightsResult = {
  complaint: InsightFinding
  strength: InsightFinding
}

function isInsightFinding(value: unknown): value is InsightFinding {
  if (typeof value !== 'object' || value === null) return false
  const v = value as Record<string, unknown>
  return (
    typeof v.found === 'boolean' &&
    (v.theme === null || typeof v.theme === 'string') &&
    (v.detail === null || typeof v.detail === 'string') &&
    typeof v.sample_size === 'number'
  )
}

function isInsightsResult(value: unknown): value is InsightsResult {
  if (typeof value !== 'object' || value === null) return false
  const v = value as Record<string, unknown>
  return isInsightFinding(v.complaint) && isInsightFinding(v.strength)
}

function extractJsonPayload(raw: string): string {
  let text = raw.trim()

  const fenceMatch = text.match(/^```(?:json)?\s*([\s\S]*?)\s*```$/i)
  if (fenceMatch) {
    text = fenceMatch[1].trim()
  }

  const firstBrace = text.indexOf('{')
  const lastBrace = text.lastIndexOf('}')
  if (firstBrace !== -1 && lastBrace !== -1 && lastBrace > firstBrace) {
    text = text.slice(firstBrace, lastBrace + 1)
  }

  return text
}

export async function POST() {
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

  const { data: reviewRows, error: reviewsError } = await serviceClient
    .from('reviews')
    .select('id, rating, review_text, review_date')
    .eq('business_id', ctx.businessId)
    .order('review_date', { ascending: false })
    .limit(REVIEW_FETCH_LIMIT)

  if (reviewsError) {
    console.error('insights/compute: failed to fetch reviews:', reviewsError)
    return NextResponse.json({ error: 'fetch_failed' }, { status: 500 })
  }

  const usableReviews = (reviewRows ?? [])
    .map((r) => ({ rating: r.rating as number, text: (r.review_text as string | null) ?? '' }))
    .filter((r) => r.text.length > 0)

  async function upsertInsights(complaint: InsightFinding, strength: InsightFinding) {
    const nowIso = new Date().toISOString()
    const { error: upsertError } = await serviceClient
      .from('dashboard_insights')
      .upsert(
        [
          {
            business_id: ctx!.businessId,
            kind: 'complaint',
            theme: complaint.theme,
            detail: complaint.detail,
            sample_size: complaint.sample_size,
            status: complaint.found ? 'ok' : 'insufficient_data',
            computed_at: nowIso,
          },
          {
            business_id: ctx!.businessId,
            kind: 'strength',
            theme: strength.theme,
            detail: strength.detail,
            sample_size: strength.sample_size,
            status: strength.found ? 'ok' : 'insufficient_data',
            computed_at: nowIso,
          },
        ],
        { onConflict: 'business_id,kind' }
      )

    if (upsertError) {
      console.error('insights/compute: upsert failed:', upsertError)
      return false
    }
    return true
  }

  if (usableReviews.length < MIN_USABLE_REVIEWS) {
    const skipped: InsightFinding = { found: false, theme: null, detail: null, sample_size: 0 }
    const ok = await upsertInsights(skipped, skipped)
    if (!ok) return NextResponse.json({ error: 'upsert_failed' }, { status: 500 })
    return NextResponse.json({
      ok: true,
      complaint: skipped,
      strength: skipped,
      tokens_used: 0,
      skipped_reason: 'insufficient_data',
    })
  }

  const prompt = buildInsightsPrompt(usableReviews)

  let message: Awaited<ReturnType<typeof anthropic.messages.create>>
  try {
    message = await anthropic.messages.create({
      model: 'claude-haiku-4-5-20251001',
      max_tokens: 400,
      messages: [{ role: 'user', content: prompt }],
    })
  } catch (anthropicErr) {
    console.error('insights/compute: Anthropic API error:', anthropicErr)
    if (anthropicErr instanceof RateLimitError) {
      return NextResponse.json(
        { error: 'ai_rate_limited', message: 'AI is at capacity right now. Try again in a few minutes.', retryable: true },
        { status: 429 }
      )
    }
    return NextResponse.json(
      { error: 'ai_unavailable', message: 'Insights are temporarily unavailable. Try again in a few minutes.', retryable: true },
      { status: 503 }
    )
  }

  const rawText = message.content[0].type === 'text' ? message.content[0].text : ''

  let parsed: InsightsResult
  try {
    const cleanedText = extractJsonPayload(rawText)
    const candidate: unknown = JSON.parse(cleanedText)
    if (!isInsightsResult(candidate)) {
      throw new Error('unexpected shape')
    }
    parsed = candidate
  } catch (parseErr) {
    console.error('insights/compute: failed to parse model output:', parseErr, 'raw:', rawText)
    return NextResponse.json({ error: 'insights_parse_failed' }, { status: 502 })
  }

  const ok = await upsertInsights(parsed.complaint, parsed.strength)
  if (!ok) return NextResponse.json({ error: 'upsert_failed' }, { status: 500 })

  return NextResponse.json({
    ok: true,
    complaint: parsed.complaint,
    strength: parsed.strength,
    tokens_used: message.usage.input_tokens + message.usage.output_tokens,
  })
}
