import { createServiceClient } from '@/lib/supabase/server'
import { getPlaceDetails } from '@/lib/places'

export const dynamic = 'force-dynamic'

const PURGE_AFTER_MS = 60 * 24 * 60 * 60 * 1000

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
      .from('competitor_snapshots')
      .delete()
      .lt('captured_at', cutoff)
      .select('id')

    if (purgeError) {
      console.error('competitor-snapshots cron: purge failed:', purgeError)
    } else {
      purged = purgedRows?.length ?? 0
    }
  } catch (err) {
    console.error('competitor-snapshots cron: purge threw:', err)
  }

  try {
    const { data: competitors, error: competitorsError } = await db
      .from('competitors')
      .select('id, business_id, place_id')

    if (competitorsError) {
      console.error('competitor-snapshots cron: failed to fetch competitors:', competitorsError)
      return Response.json({ ok: false, error: 'fetch_failed', purged }, { status: 500 })
    }

    const rows = competitors ?? []

    if (rows.length === 0) {
      return Response.json({ ok: true, competitors: 0, captured: 0, skipped: 0, purged })
    }

    const placeIds = [...new Set(rows.map((r) => r.place_id as string))]
    const details = await getPlaceDetails(placeIds)
    const detailsByPlaceId = new Map(details.map((d) => [d.placeId, d]))

    let skipped = 0
    const snapshotRows: {
      competitor_id: string
      business_id: string
      rating: number | null
      review_count: number | null
    }[] = []

    for (const row of rows) {
      const detail = detailsByPlaceId.get(row.place_id as string)
      if (!detail || (detail.rating === null && detail.reviewCount === null)) {
        skipped++
        continue
      }
      snapshotRows.push({
        competitor_id: row.id as string,
        business_id: row.business_id as string,
        rating: detail.rating,
        review_count: detail.reviewCount,
      })
    }

    let captured = 0
    if (snapshotRows.length > 0) {
      const { error: insertError } = await db.from('competitor_snapshots').insert(snapshotRows)
      if (insertError) {
        console.error('competitor-snapshots cron: batch insert failed:', insertError)
        return Response.json(
          { ok: false, error: 'insert_failed', competitors: rows.length, captured: 0, skipped, purged },
          { status: 500 }
        )
      }
      captured = snapshotRows.length
    }

    return Response.json({ ok: true, competitors: rows.length, captured, skipped, purged })
  } catch (err) {
    console.error('competitor-snapshots cron: capture phase threw:', err)
    return Response.json({ ok: false, error: 'capture_failed', purged }, { status: 500 })
  }
}
