import { createServiceClient } from '@/lib/supabase/server'

export const dynamic = 'force-dynamic'

const PURGE_AFTER_MS = 60 * 24 * 60 * 60 * 1000
const WINDOW_MS = 7 * 24 * 60 * 60 * 1000
const MIN_SAMPLE_FOR_PEAK = 3
const CHUNK_SIZE = 100

export async function GET(request: Request) {
  const authHeader = request.headers.get('authorization')
  if (authHeader !== `Bearer ${process.env.CRON_SECRET}`) {
    return new Response('Unauthorized', { status: 401 })
  }

  const db = createServiceClient()

  // Purge runs first and is isolated from the capture phase below — a
  // purge failure must not block new snapshots, and vice versa.
  let purged = 0
  try {
    const cutoff = new Date(Date.now() - PURGE_AFTER_MS).toISOString()
    const { data: purgedRows, error: purgeError } = await db
      .from('review_timing_snapshots')
      .delete()
      .lt('captured_at', cutoff)
      .select('id')

    if (purgeError) {
      console.error('review-timing cron: purge failed:', purgeError)
    } else {
      purged = purgedRows?.length ?? 0
    }
  } catch (err) {
    console.error('review-timing cron: purge threw:', err)
  }

  try {
    const windowStart = new Date(Date.now() - WINDOW_MS).toISOString()

    const { data: reviewRows, error: reviewsError } = await db
      .from('reviews')
      .select('id, business_id, review_date')
      .gte('review_date', windowStart)

    if (reviewsError) {
      console.error('review-timing cron: failed to fetch reviews:', reviewsError)
      return Response.json({ ok: false, error: 'fetch_failed', purged }, { status: 500 })
    }

    const reviews = reviewRows ?? []

    if (reviews.length === 0) {
      return Response.json({ ok: true, businesses: 0, captured: 0, purged })
    }

    // Reply timestamps live on ai_responses (posted_at), not on reviews —
    // pull the first posted reply per review_id in the window.
    const reviewIds = reviews.map((r) => r.id as string)
    const postedAtByReviewId = new Map<string, string>()

    for (let i = 0; i < reviewIds.length; i += CHUNK_SIZE) {
      const chunk = reviewIds.slice(i, i + CHUNK_SIZE)
      const { data: postedRows, error: postedError } = await db
        .from('ai_responses')
        .select('review_id, posted_at')
        .eq('status', 'posted')
        .in('review_id', chunk)

      if (postedError) {
        console.error('review-timing cron: failed to fetch posted replies:', postedError)
        continue
      }

      for (const row of postedRows ?? []) {
        const reviewId = row.review_id as string | null
        const postedAt = row.posted_at as string | null
        if (reviewId && postedAt && !postedAtByReviewId.has(reviewId)) {
          postedAtByReviewId.set(reviewId, postedAt)
        }
      }
    }

    const byBusiness = new Map<string, { id: string; review_date: string }[]>()
    for (const r of reviews) {
      const businessId = r.business_id as string
      const list = byBusiness.get(businessId) ?? []
      list.push({ id: r.id as string, review_date: r.review_date as string })
      byBusiness.set(businessId, list)
    }

    const weekEnding = new Date().toISOString().slice(0, 10)
    const snapshotRows: {
      business_id: string
      week_ending: string
      peak_review_hour: number | null
      avg_response_hours: number | null
      sample_size: number
    }[] = []

    for (const [businessId, businessReviews] of byBusiness) {
      // Peak hour is computed in UTC — review_date is stored timestamptz,
      // so getUTCHours() is stable regardless of server timezone.
      const hourCounts = new Array(24).fill(0)
      for (const r of businessReviews) {
        hourCounts[new Date(r.review_date).getUTCHours()]++
      }
      const maxCount = Math.max(...hourCounts)
      const peakReviewHour =
        businessReviews.length >= MIN_SAMPLE_FOR_PEAK && maxCount > 0
          ? hourCounts.indexOf(maxCount)
          : null

      const responseHours: number[] = []
      for (const r of businessReviews) {
        const postedAt = postedAtByReviewId.get(r.id)
        if (!postedAt) continue
        const hours = (new Date(postedAt).getTime() - new Date(r.review_date).getTime()) / (60 * 60 * 1000)
        if (hours >= 0) responseHours.push(hours)
      }
      const avgResponseHours =
        responseHours.length > 0
          ? responseHours.reduce((sum, h) => sum + h, 0) / responseHours.length
          : null

      snapshotRows.push({
        business_id: businessId,
        week_ending: weekEnding,
        peak_review_hour: peakReviewHour,
        avg_response_hours: avgResponseHours,
        sample_size: businessReviews.length,
      })
    }

    let captured = 0
    if (snapshotRows.length > 0) {
      const { error: insertError } = await db.from('review_timing_snapshots').insert(snapshotRows)
      if (insertError) {
        console.error('review-timing cron: batch insert failed:', insertError)
        return Response.json(
          { ok: false, error: 'insert_failed', businesses: byBusiness.size, captured: 0, purged },
          { status: 500 }
        )
      }
      captured = snapshotRows.length
    }

    return Response.json({ ok: true, businesses: byBusiness.size, captured, purged })
  } catch (err) {
    console.error('review-timing cron: capture phase threw:', err)
    return Response.json({ ok: false, error: 'capture_failed', purged }, { status: 500 })
  }
}
