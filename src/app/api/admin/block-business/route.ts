import { NextRequest, NextResponse } from 'next/server'
import { createServiceClient, createClient } from '@/lib/supabase/server'
import Stripe from 'stripe'

const FOUNDER_EMAIL = 'nishantaduttaa@gmail.com'
const stripe = new Stripe(process.env.STRIPE_SECRET_KEY!)

export async function POST(req: NextRequest) {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()
  if (!user || user.email !== FOUNDER_EMAIL) {
    return NextResponse.json({ error: 'unauthorized' }, { status: 403 })
  }

  const body = await req.json().catch(() => null)
  if (!body || typeof body.business_id !== 'string' || typeof body.reason !== 'string') {
    return NextResponse.json({ error: 'invalid payload' }, { status: 400 })
  }
  if (body.reason.trim().length < 5 || body.reason.length > 500) {
    return NextResponse.json({ error: 'reason must be 5-500 chars' }, { status: 400 })
  }

  const db = createServiceClient()

  const { data: business, error: bErr } = await db
    .from('businesses')
    .select('id, name, stripe_customer_id')
    .eq('id', body.business_id)
    .maybeSingle()
  if (bErr || !business) {
    return NextResponse.json({ error: 'business not found' }, { status: 404 })
  }

  if (business.stripe_customer_id) {
    try {
      const subs = await stripe.subscriptions.list({
        customer: business.stripe_customer_id,
        status: 'active',
        limit: 5,
      })
      for (const sub of subs.data) {
        await stripe.subscriptions.cancel(sub.id, {
          prorate: false,
          invoice_now: false,
        })
      }
    } catch (e) {
      console.error('[block-business] stripe cancel failed:', e)
    }
  }

  const { data: blockRow, error: blockErr } = await db
    .from('blocked_businesses')
    .insert({
      business_id: business.id,
      reason: body.reason.trim(),
      blocked_by: user.id,
    })
    .select('id')
    .single()
  if (blockErr) {
    if (blockErr.message.includes('duplicate key')) {
      return NextResponse.json({ error: 'already blocked' }, { status: 409 })
    }
    return NextResponse.json({ error: blockErr.message }, { status: 500 })
  }

  await db
    .from('businesses')
    .update({ risk_level: 'red', subscription_status: 'canceled' })
    .eq('id', business.id)

  await db.from('risk_signals').insert({
    business_id: business.id,
    signal_type: 'tos_violation',
    severity: 'high',
    payload: { reason: body.reason.trim(), blocked_by: user.email },
  })

  // NOTE Day 54: block email is intentionally NOT sent. Day 55 ships
  // the /blocked page, /appeal flow, and the block notice email. Do not
  // add Resend imports or email sends in this file in Phase B.

  return NextResponse.json({ success: true, blocked_id: blockRow.id })
}
