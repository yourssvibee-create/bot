import { NextResponse } from 'next/server'
import { createClient, createServiceClient } from '@/lib/supabase/server'

const ADMIN_EMAIL = 'nishantaduttaa@gmail.com'

type Risk = 'red' | 'yellow' | 'green'

type RawEvent = {
  id: string
  ip_address: string
  business_id: string | null
  attempted_at: string
  limit_type: 'hourly' | 'daily'
  reviewed: boolean
  businesses: { id: string; name: string; subscription_tier: string; created_at: string } | null
}

type BusinessSummary = {
  id: string
  name: string
  tier: string
  account_age_days: number
  signed_up_from_this_ip: boolean
  ai_replies_30d: number
  hits: number
  risk: Risk
}

type IpAbuseGroup = {
  ip_address: string
  total_hits: number
  hourly_hits: number
  daily_hits: number
  first_seen: string
  last_seen: string
  signups_from_ip_24h: number
  businesses: BusinessSummary[]
  reviewed: boolean
}

function computeRisk(tier: string, ageDays: number, signedUpFromIp: boolean): Risk {
  if (tier === 'noob' && (signedUpFromIp || ageDays < 7)) return 'red'
  if (
    (tier === 'chad' || tier === 'gigachad' || tier === 'lifetime') &&
    ageDays >= 30 &&
    !signedUpFromIp
  ) return 'green'
  return 'yellow'
}

export async function GET() {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()
  if (!user || user.email !== ADMIN_EMAIL) {
    return new NextResponse('Forbidden', { status: 403 })
  }

  const service = createServiceClient()
  const sevenDaysAgo = new Date(Date.now() - 7 * 24 * 60 * 60 * 1000).toISOString()
  const twentyFourHoursAgo = new Date(Date.now() - 24 * 60 * 60 * 1000).toISOString()
  const thirtyDaysAgo = new Date(Date.now() - 30 * 24 * 60 * 60 * 1000).toISOString()

  const { data: rawData, error: eventsError } = await service
    .from('ip_rate_limit_events')
    .select('id, ip_address, business_id, attempted_at, limit_type, reviewed, businesses(id, name, subscription_tier, created_at)')
    .gte('attempted_at', sevenDaysAgo)
    .order('attempted_at', { ascending: false })

  if (eventsError) {
    return NextResponse.json({ error: 'events_fetch_failed' }, { status: 500 })
  }

  const events = (rawData ?? []) as unknown as RawEvent[]

  // Collect unique IPs and business_ids for fan-out queries
  const uniqueIps = Array.from(new Set(events.map(e => e.ip_address)))
  const uniqueBizIds = Array.from(new Set(events.map(e => e.business_id).filter((id): id is string => !!id)))

  // 1. Total completed signups per IP, last 24h
  const signupCountsByIp = new Map<string, number>()
  // 2. Set of "this business signed up from this IP" pairs (any time, not just 24h)
  const signedUpFromIpPairs = new Set<string>() // key = `${ip}::${business_id}`

  if (uniqueIps.length > 0) {
    const { data: signupRows, error: signupErr } = await service
      .from('signup_attempts')
      .select('ip_address, business_id, attempted_at, outcome')
      .in('ip_address', uniqueIps)
      .eq('outcome', 'completed')

    if (!signupErr && signupRows) {
      for (const row of signupRows) {
        // For "signed up from this IP" — match any completed signup of this business from this IP, ever
        if (row.business_id) {
          signedUpFromIpPairs.add(`${row.ip_address}::${row.business_id}`)
        }
        // For "X signups from this IP, last 24h"
        if (row.attempted_at >= twentyFourHoursAgo) {
          signupCountsByIp.set(row.ip_address, (signupCountsByIp.get(row.ip_address) ?? 0) + 1)
        }
      }
    }
  }

  // 3. AI replies in last 30d per business
  const repliesCountByBiz = new Map<string, number>()

  if (uniqueBizIds.length > 0) {
    const { data: replyRows, error: replyErr } = await service
      .from('ai_responses')
      .select('business_id')
      .in('business_id', uniqueBizIds)
      .gte('created_at', thirtyDaysAgo)

    if (!replyErr && replyRows) {
      for (const row of replyRows) {
        if (row.business_id) {
          repliesCountByBiz.set(row.business_id, (repliesCountByBiz.get(row.business_id) ?? 0) + 1)
        }
      }
    }
  }

  // Group events by IP, aggregate business hits
  const ipMap = new Map<string, {
    group: Omit<IpAbuseGroup, 'businesses'>
    bizHits: Map<string, { name: string; tier: string; createdAt: string; hits: number }>
  }>()

  for (const ev of events) {
    let entry = ipMap.get(ev.ip_address)
    if (!entry) {
      entry = {
        group: {
          ip_address: ev.ip_address,
          total_hits: 0,
          hourly_hits: 0,
          daily_hits: 0,
          first_seen: ev.attempted_at,
          last_seen: ev.attempted_at,
          signups_from_ip_24h: signupCountsByIp.get(ev.ip_address) ?? 0,
          reviewed: true,
        },
        bizHits: new Map(),
      }
      ipMap.set(ev.ip_address, entry)
    }
    const g = entry.group
    g.total_hits++
    if (ev.limit_type === 'hourly') g.hourly_hits++
    else g.daily_hits++
    if (ev.attempted_at > g.last_seen) g.last_seen = ev.attempted_at
    if (ev.attempted_at < g.first_seen) g.first_seen = ev.attempted_at
    if (!ev.reviewed) g.reviewed = false

    if (ev.business_id) {
      const biz = ev.businesses
      const existing = entry.bizHits.get(ev.business_id)
      if (existing) {
        existing.hits++
      } else {
        entry.bizHits.set(ev.business_id, {
          name: biz?.name ?? 'Unknown',
          tier: biz?.subscription_tier ?? 'unknown',
          createdAt: biz?.created_at ?? new Date().toISOString(),
          hits: 1,
        })
      }
    }
  }

  // Build final response
  const now = Date.now()
  const groups: IpAbuseGroup[] = Array.from(ipMap.entries()).map(([ip, entry]) => {
    const businesses: BusinessSummary[] = Array.from(entry.bizHits.entries()).map(([bizId, b]) => {
      const ageDays = Math.floor((now - new Date(b.createdAt).getTime()) / (1000 * 60 * 60 * 24))
      const signedUp = signedUpFromIpPairs.has(`${ip}::${bizId}`)
      return {
        id: bizId,
        name: b.name,
        tier: b.tier,
        account_age_days: ageDays,
        signed_up_from_this_ip: signedUp,
        ai_replies_30d: repliesCountByBiz.get(bizId) ?? 0,
        hits: b.hits,
        risk: computeRisk(b.tier, ageDays, signedUp),
      }
    }).sort((a, b) => b.hits - a.hits)

    return { ...entry.group, businesses }
  }).sort((a, b) => b.total_hits - a.total_hits)

  return NextResponse.json({ groups, fetchedAt: new Date().toISOString() })
}
