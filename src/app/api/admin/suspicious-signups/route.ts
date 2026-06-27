import { NextRequest } from 'next/server'
import { createClient, createServiceClient } from '@/lib/supabase/server'

const ADMIN_EMAIL = 'nishantaduttaa@gmail.com'

export async function GET(_req: NextRequest) {
  try {
    const supabase = await createClient()
    const { data: { user } } = await supabase.auth.getUser()
    if (!user || user.email !== ADMIN_EMAIL) {
      return new Response('Forbidden', { status: 403 })
    }

    const serviceClient = createServiceClient()
    const since = new Date(Date.now() - 24 * 60 * 60 * 1000).toISOString()

    const { data, error } = await serviceClient
      .from('signup_attempts')
      .select('ip_address, email, attempted_at, outcome, reviewed')
      .in('outcome', ['flag_shown_abandoned', 'flag_dismissed'])
      .gte('attempted_at', since)
      .order('attempted_at', { ascending: false })

    if (error) throw error

    // Group by IP — application-side to keep the response shape flexible
    const groups = new Map<string, {
      ip_address: string
      emails: string[]
      count: number
      first_seen: string
      last_seen: string
      outcomes: string[]
      reviewed: boolean
    }>()

    for (const row of data ?? []) {
      const ip = row.ip_address ?? 'unknown'
      const existing = groups.get(ip)
      if (existing) {
        if (row.email && !existing.emails.includes(row.email)) existing.emails.push(row.email)
        existing.count++
        existing.outcomes.push(row.outcome)
        if (row.attempted_at < existing.first_seen) existing.first_seen = row.attempted_at
        if (row.attempted_at > existing.last_seen) existing.last_seen = row.attempted_at
        // Any unreviewed row keeps the group unreviewed
        if (row.reviewed === false) existing.reviewed = false
      } else {
        groups.set(ip, {
          ip_address: ip,
          emails: row.email ? [row.email] : [],
          count: 1,
          first_seen: row.attempted_at,
          last_seen: row.attempted_at,
          outcomes: [row.outcome],
          reviewed: row.reviewed ?? false,
        })
      }
    }

    const result = Array.from(groups.values()).sort((a, b) => b.count - a.count)

    return Response.json({ groups: result, fetchedAt: new Date().toISOString() })
  } catch (err) {
    console.error('suspicious-signups GET error:', err)
    return Response.json({ error: 'Failed to load data' }, { status: 500 })
  }
}
