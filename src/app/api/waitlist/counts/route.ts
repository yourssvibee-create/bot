import { createClient } from '@supabase/supabase-js'

export async function GET() {
  try {
    const supabase = createClient(
      process.env.NEXT_PUBLIC_SUPABASE_URL!,
      process.env.SUPABASE_SERVICE_ROLE_KEY!,
      { auth: { autoRefreshToken: false, persistSession: false } }
    )

    const { data, error } = await supabase.from('waitlist').select('country')

    if (error) {
      console.error('Waitlist counts fetch error:', error)
      return Response.json({ error: 'Failed to fetch counts' }, { status: 500 })
    }

    const counts = { us: 0, ca: 0, uk: 0, au: 0, other: 0, total: 0 }
    for (const row of data ?? []) {
      const c = row.country
      counts.total++
      if (c === 'US') counts.us++
      else if (c === 'CA') counts.ca++
      else if (c === 'UK') counts.uk++
      else if (c === 'AU') counts.au++
      else counts.other++
    }

    return Response.json(counts, {
      headers: { 'Cache-Control': 'public, s-maxage=60, stale-while-revalidate=120' },
    })
  } catch (err) {
    console.error('Waitlist counts handler error:', err)
    return Response.json({ error: 'Failed to fetch counts' }, { status: 500 })
  }
}
