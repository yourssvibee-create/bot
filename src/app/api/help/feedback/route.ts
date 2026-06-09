import { type NextRequest } from 'next/server'
import { createClient } from '@/lib/supabase/server'

// In-memory rate limiter — max 5 requests per IP per 10 minutes.
// Resets per serverless instance; sufficient for low-volume feedback.
const rateLimitMap = new Map<string, { count: number; resetAt: number }>()
const RATE_LIMIT_MAX = 5
const RATE_LIMIT_WINDOW_MS = 10 * 60 * 1000

function isRateLimited(ip: string): boolean {
  const now = Date.now()
  const entry = rateLimitMap.get(ip)
  if (!entry || now > entry.resetAt) {
    rateLimitMap.set(ip, { count: 1, resetAt: now + RATE_LIMIT_WINDOW_MS })
    return false
  }
  if (entry.count >= RATE_LIMIT_MAX) return true
  entry.count++
  return false
}

export async function POST(request: NextRequest) {
  const ip = request.headers.get('x-forwarded-for') ?? '127.0.0.1'
  if (isRateLimited(ip)) {
    return Response.json({ error: 'rate_limited' }, { status: 429 })
  }

  let body: unknown
  try {
    body = await request.json()
  } catch {
    return Response.json({ error: 'missing_fields' }, { status: 400 })
  }

  if (typeof body !== 'object' || body === null) {
    return Response.json({ error: 'missing_fields' }, { status: 400 })
  }

  const { article_slug: rawSlug, category: rawCategory, helpful } =
    body as Record<string, unknown>

  if (rawSlug === undefined || rawCategory === undefined || helpful === undefined) {
    return Response.json({ error: 'missing_fields' }, { status: 400 })
  }

  if (typeof helpful !== 'boolean') {
    return Response.json({ error: 'invalid_fields' }, { status: 400 })
  }

  if (typeof rawSlug !== 'string' || typeof rawCategory !== 'string') {
    return Response.json({ error: 'invalid_fields' }, { status: 400 })
  }

  const article_slug = rawSlug.slice(0, 200)
  const category = rawCategory.slice(0, 100)

  const supabase = await createClient()
  const { error } = await supabase
    .from('help_feedback')
    .insert({ article_slug, category, helpful })

  if (error) {
    console.error('[help/feedback] insert error:', error)
    return Response.json({ error: 'insert_failed' }, { status: 500 })
  }

  return Response.json({ ok: true })
}
