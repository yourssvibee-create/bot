import { NextResponse } from 'next/server'
import { createClient } from '@/lib/supabase/server'

export const runtime = 'nodejs'
export const dynamic = 'force-dynamic'

const SENTRY_ORG = 'ominvo'
const SENTRY_PROJECT = 'javascript-nextjs'
const SENTRY_API_BASE = 'https://sentry.io/api/0'
const ADMIN_EMAIL = 'nishantaduttaa@gmail.com'

export async function GET(req: Request) {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()
  if (!user) {
    return NextResponse.json({ error: 'Unauthorized' }, { status: 401 })
  }
  if (user.email !== ADMIN_EMAIL) {
    return NextResponse.json({ error: 'Forbidden' }, { status: 403 })
  }

  if (!process.env.SENTRY_API_TOKEN) {
    return NextResponse.json({ error: 'Sentry not configured' }, { status: 500 })
  }

  const { searchParams } = new URL(req.url)
  const statsPeriod = (searchParams.get('statsPeriod') ?? '24h') as '1h' | '24h' | '7d' | '14d' | '30d'
  const level = (searchParams.get('level') ?? 'all') as 'error' | 'warning' | 'info' | 'fatal' | 'debug' | 'all'
  const limitRaw = Number(searchParams.get('limit') ?? '25')
  const limit = Math.min(Math.max(1, isNaN(limitRaw) ? 25 : limitRaw), 100)

  let query = 'is:unresolved'
  if (level !== 'all') query += ` level:${level}`

  const params = new URLSearchParams({
    statsPeriod,
    environment: 'production',
    query,
    limit: String(limit),
  })

  const sentryUrl = `${SENTRY_API_BASE}/projects/${SENTRY_ORG}/${SENTRY_PROJECT}/issues/?${params.toString()}`

  let sentryRes: Response
  try {
    sentryRes = await fetch(sentryUrl, {
      headers: { Authorization: `Bearer ${process.env.SENTRY_API_TOKEN}` },
    })
  } catch (err) {
    const msg = err instanceof Error ? err.message : 'Unknown error'
    return NextResponse.json({ error: 'Sentry unreachable', details: msg }, { status: 503 })
  }

  if (!sentryRes.ok) {
    const body = await sentryRes.text().catch(() => '')
    return NextResponse.json(
      { error: `Sentry returned ${sentryRes.status}`, details: body.slice(0, 500) },
      { status: 503 }
    )
  }

  const raw: unknown[] = await sentryRes.json()

  const issues = raw.map((issue: unknown) => {
    const i = issue as Record<string, unknown>
    const metadata = i.metadata as Record<string, unknown> | null
    return {
      id: i.id as string,
      shortId: i.shortId as string,
      title: i.title as string,
      culprit: (i.culprit as string | null) ?? null,
      level: i.level as string,
      status: i.status as string,
      count: i.count as string,
      userCount: i.userCount as number,
      firstSeen: i.firstSeen as string,
      lastSeen: i.lastSeen as string,
      permalink: i.permalink as string,
      metadataValue: (metadata?.value as string | null) ?? null,
      metadataType: (metadata?.type as string | null) ?? null,
    }
  })

  return NextResponse.json({
    issues,
    count: issues.length,
    filters: { statsPeriod, level, environment: 'production', limit },
    fetchedAt: new Date().toISOString(),
  })
}
