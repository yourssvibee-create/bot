import { NextResponse } from 'next/server'
import { createClient } from '@/lib/supabase/server'
import Stripe from 'stripe'

export const runtime = 'nodejs'
export const dynamic = 'force-dynamic'

export async function GET() {
  const results: Record<string, 'ok' | 'error'> = {}

  // Check Supabase
  try {
    const supabase = await createClient()
    const { error } = await supabase.from('businesses').select('id').limit(1)
    results.supabase = error ? 'error' : 'ok'
  } catch {
    results.supabase = 'error'
  }

  // Check Stripe
  try {
    const stripe = new Stripe(process.env.STRIPE_SECRET_KEY!)
    await stripe.balance.retrieve()
    results.stripe = 'ok'
  } catch {
    results.stripe = 'error'
  }

  // Check Anthropic reachability (lightweight — just checks env var present)
  results.anthropic = process.env.ANTHROPIC_API_KEY ? 'ok' : 'error'

  const allOk = Object.values(results).every(v => v === 'ok')

  return NextResponse.json(
    { status: allOk ? 'ok' : 'degraded', services: results },
    { status: allOk ? 200 : 503 }
  )
}
