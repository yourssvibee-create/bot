import Anthropic, { RateLimitError } from '@anthropic-ai/sdk'
import { createServiceClient } from '@/lib/supabase/server'
import { buildInsightsPrompt } from '@/lib/prompts/insights'

export const dynamic = 'force-dynamic'
export const runtime = 'nodejs'

const anthropic = new Anthropic({ apiKey: process.env.ANTHROPIC_API_KEY })

const REVIEW_FETCH_LIMIT = 40
const MIN_USABLE_REVIEWS = 5

// Replicated from src/app/api/insights/compute/route.ts — that route exports
// nothing reusable and is out of scope to edit here, so this mirrors its
// fetch -> prompt -> call -> parse -> upsert logic faithfully.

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

export async function GET(request: Request) {
  const authHeader = request.headers.get('authorization')
  if (authHeader !== `Bearer ${process.env.CRON_SECRET}`) {
    return new Response('Unauthorized', { status: 401 })
  }

  const db = createServiceClient()

  const { data: businesses, error: businessesError } = await db
    .from('businesses')
    .select('id')
    .in('subscription_tier', ['chad', 'gigachad'])

  if (businessesError) {
    console.error('generate-insights cron: failed to fetch businesses:', businessesError)
    return Response.json({ computed: 0, skipped: 0, failed: 0 }, { status: 500 })
  }

  let computed = 0
  let skipped = 0
  let failed = 0

  for (const business of businesses ?? []) {
    const businessId = business.id as string

    try {
      // Cost guard: skip businesses with no review activity since their last computation.
      const { data: existingRow } = await db
        .from('dashboard_insights')
        .select('computed_at')
        .eq('business_id', businessId)
        .eq('kind', 'complaint')
        .maybeSingle()

      let needsRecompute = true
      if (existingRow?.computed_at) {
        const { count: newReviewCount, error: newReviewError } = await db
          .from('reviews')
          .select('id', { count: 'exact', head: true })
          .eq('business_id', businessId)
          .gt('created_at', existingRow.computed_at as string)

        if (newReviewError) throw newReviewError
        needsRecompute = (newReviewCount ?? 0) > 0
      }

      if (!needsRecompute) {
        skipped++
        continue
      }

      const { data: reviewRows, error: reviewsError } = await db
        .from('reviews')
        .select('id, rating, review_text, review_date')
        .eq('business_id', businessId)
        .order('review_date', { ascending: false })
        .limit(REVIEW_FETCH_LIMIT)

      if (reviewsError) throw reviewsError

      const usableReviews = (reviewRows ?? [])
        .map((r) => ({ rating: r.rating as number, text: (r.review_text as string | null) ?? '' }))
        .filter((r) => r.text.length > 0)

      const nowIso = new Date().toISOString()

      async function upsertInsights(complaint: InsightFinding, strength: InsightFinding) {
        const { error: upsertError } = await db
          .from('dashboard_insights')
          .upsert(
            [
              {
                business_id: businessId,
                kind: 'complaint',
                theme: complaint.theme,
                detail: complaint.detail,
                sample_size: complaint.sample_size,
                status: complaint.found ? 'ok' : 'insufficient_data',
                computed_at: nowIso,
              },
              {
                business_id: businessId,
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
        if (upsertError) throw upsertError
      }

      if (usableReviews.length < MIN_USABLE_REVIEWS) {
        const skippedFinding: InsightFinding = { found: false, theme: null, detail: null, sample_size: 0 }
        await upsertInsights(skippedFinding, skippedFinding)
        computed++
        continue
      }

      const prompt = buildInsightsPrompt(usableReviews)

      const message = await anthropic.messages.create({
        model: 'claude-haiku-4-5-20251001',
        max_tokens: 400,
        messages: [{ role: 'user', content: prompt }],
      })

      const rawText = message.content[0].type === 'text' ? message.content[0].text : ''
      const cleanedText = extractJsonPayload(rawText)
      const candidate: unknown = JSON.parse(cleanedText)
      if (!isInsightsResult(candidate)) {
        throw new Error('unexpected shape from model')
      }

      await upsertInsights(candidate.complaint, candidate.strength)
      computed++
    } catch (err) {
      if (err instanceof RateLimitError) {
        console.error(`generate-insights cron: rate limited on business ${businessId}:`, err)
      } else {
        console.error(`generate-insights cron: failed for business ${businessId}:`, err)
      }
      failed++
    }
  }

  return Response.json({ computed, skipped, failed })
}
