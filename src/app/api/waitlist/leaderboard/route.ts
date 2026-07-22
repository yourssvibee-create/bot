import { createClient } from '@supabase/supabase-js'

export const revalidate = 60

function toDisplayName(name: string | null | undefined): string {
  if (!name || !name.trim()) return 'Anonymous'
  const parts = name.trim().split(/\s+/)
  const first = parts[0]
  if (parts.length === 1) return first
  const lastInitial = parts[parts.length - 1][0]
  return `${first} ${lastInitial.toUpperCase()}.`
}

export async function GET() {
  try {
    const supabase = createClient(
      process.env.NEXT_PUBLIC_SUPABASE_URL!,
      process.env.SUPABASE_SERVICE_ROLE_KEY!,
      { auth: { autoRefreshToken: false, persistSession: false } }
    )

    const [{ data: allRows, error: allError }, { data: referredRows, error: referredError }] = await Promise.all([
      supabase.from('waitlist').select('referral_code, name'),
      supabase.from('waitlist').select('referred_by').not('referred_by', 'is', null),
    ])

    if (allError || referredError) {
      console.error('Leaderboard fetch error:', allError ?? referredError)
      return Response.json({ error: 'Failed to fetch leaderboard' }, { status: 500 })
    }

    const nameByCode = new Map<string, string | null>()
    for (const row of allRows ?? []) {
      if (row.referral_code) nameByCode.set(row.referral_code, row.name)
    }

    const countByCode = new Map<string, number>()
    for (const row of referredRows ?? []) {
      if (!row.referred_by) continue
      countByCode.set(row.referred_by, (countByCode.get(row.referred_by) ?? 0) + 1)
    }

    const leaderboard = [...countByCode.entries()]
      .map(([code, count]) => ({
        display_name: toDisplayName(nameByCode.get(code)),
        count,
      }))
      .sort((a, b) => b.count - a.count || a.display_name.localeCompare(b.display_name))
      .slice(0, 3)

    return Response.json({ leaderboard }, {
      headers: { 'Cache-Control': 'public, s-maxage=60, stale-while-revalidate=120' },
    })
  } catch (err) {
    console.error('Leaderboard handler error:', err)
    return Response.json({ error: 'Failed to fetch leaderboard' }, { status: 500 })
  }
}
