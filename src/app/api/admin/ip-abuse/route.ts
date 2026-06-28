import { NextResponse } from 'next/server'
import { createClient, createServiceClient } from '@/lib/supabase/server'

const ADMIN_EMAIL = 'nishantaduttaa@gmail.com'

type RawEvent = {
  id: string
  ip_address: string
  business_id: string | null
  attempted_at: string
  limit_type: 'hourly' | 'daily'
  reviewed: boolean
  businesses: { id: string; name: string } | null
}

type BusinessSummary = { id: string; name: string; hits: number }

type IpAbuseGroup = {
  ip_address: string
  total_hits: number
  hourly_hits: number
  daily_hits: number
  first_seen: string
  last_seen: string
  businesses: BusinessSummary[]
  reviewed: boolean
}

export async function GET() {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()
  if (!user || user.email !== ADMIN_EMAIL) {
    return new NextResponse('Forbidden', { status: 403 })
  }

  const service = createServiceClient()
  const since = new Date(Date.now() - 7 * 24 * 60 * 60 * 1000).toISOString()

  const { data, error } = await service
    .from('ip_rate_limit_events')
    .select('id, ip_address, business_id, attempted_at, limit_type, reviewed, businesses(id, name)')
    .gte('attempted_at', since)
    .order('attempted_at', { ascending: false })

  if (error) {
    return NextResponse.json({ error: 'fetch_failed' }, { status: 500 })
  }

  const events = (data ?? []) as unknown as RawEvent[]

  const map = new Map<string, { group: IpAbuseGroup; bizMap: Map<string, BusinessSummary> }>()

  for (const ev of events) {
    let entry = map.get(ev.ip_address)
    if (!entry) {
      entry = {
        group: {
          ip_address: ev.ip_address,
          total_hits: 0,
          hourly_hits: 0,
          daily_hits: 0,
          first_seen: ev.attempted_at,
          last_seen: ev.attempted_at,
          businesses: [],
          reviewed: true,
        },
        bizMap: new Map(),
      }
      map.set(ev.ip_address, entry)
    }
    const g = entry.group
    g.total_hits++
    if (ev.limit_type === 'hourly') g.hourly_hits++
    else g.daily_hits++
    if (ev.attempted_at > g.last_seen) g.last_seen = ev.attempted_at
    if (ev.attempted_at < g.first_seen) g.first_seen = ev.attempted_at
    if (!ev.reviewed) g.reviewed = false

    if (ev.business_id) {
      const existing = entry.bizMap.get(ev.business_id)
      if (existing) {
        existing.hits++
      } else {
        entry.bizMap.set(ev.business_id, {
          id: ev.business_id,
          name: ev.businesses?.name ?? 'Unknown',
          hits: 1,
        })
      }
    }
  }

  const groups: IpAbuseGroup[] = Array.from(map.values())
    .map(e => ({ ...e.group, businesses: Array.from(e.bizMap.values()).sort((a, b) => b.hits - a.hits) }))
    .sort((a, b) => b.total_hits - a.total_hits)

  return NextResponse.json({ groups, fetchedAt: new Date().toISOString() })
}
