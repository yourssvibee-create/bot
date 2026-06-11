import { NextResponse } from 'next/server'
import Stripe from 'stripe'
import { createClient } from '@/lib/supabase/server'

const stripe = new Stripe(process.env.STRIPE_SECRET_KEY!, { apiVersion: '2026-04-22.dahlia' })

export async function GET() {
  // Admin gate — hardcoded email, consistent with existing admin pattern
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()
  if (!user || user.email !== 'nishantaduttaa@gmail.com') {
    return NextResponse.json({ error: 'Forbidden' }, { status: 403 })
  }

  const CHAD_PRICE_ID = process.env.STRIPE_CHAD_PRICE_ID!
  const GIGACHAD_PRICE_ID = process.env.STRIPE_GIGACHAD_PRICE_ID!
  const CHAD_ANNUAL_PRICE_ID = process.env.STRIPE_CHAD_ANNUAL_PRICE_ID!
  const GIGACHAD_ANNUAL_PRICE_ID = process.env.STRIPE_GIGACHAD_ANNUAL_PRICE_ID!

  try {
    // Fetch all active subscriptions (auto-paginates up to 100 — fine until scale)
    const subscriptions = await stripe.subscriptions.list({
      status: 'active',
      limit: 100,
      expand: ['data.items.data.price'],
    })

    let mrr = 0
    let chadCount = 0
    let gigachadCount = 0
    let chadMrr = 0
    let gigachadMrr = 0
    let unknownCount = 0

    for (const sub of subscriptions.data) {
      for (const item of sub.items.data) {
        const priceId = item.price.id
        const unitAmount = item.price.unit_amount ?? 0
        if (priceId === CHAD_PRICE_ID) {
          const m = unitAmount / 100
          mrr += m
          chadMrr += m
          chadCount++
        } else if (priceId === GIGACHAD_PRICE_ID) {
          const m = unitAmount / 100
          mrr += m
          gigachadMrr += m
          gigachadCount++
        } else if (priceId === CHAD_ANNUAL_PRICE_ID) {
          const m = unitAmount / 100 / 12
          mrr += m
          chadMrr += m
          chadCount++
        } else if (priceId === GIGACHAD_ANNUAL_PRICE_ID) {
          const m = unitAmount / 100 / 12
          mrr += m
          gigachadMrr += m
          gigachadCount++
        } else {
          // Future-proof: count unknown prices but don't guess the amount
          unknownCount++
        }
      }
    }

    mrr = Math.round(mrr * 100) / 100
    chadMrr = Math.round(chadMrr * 100) / 100
    gigachadMrr = Math.round(gigachadMrr * 100) / 100

    const totalPaying = chadCount + gigachadCount
    const arpu = totalPaying > 0 ? Math.round(mrr / totalPaying) : 0

    return NextResponse.json({
      mrr,
      arpu,
      totalPaying,
      breakdown: {
        chad: chadCount,
        gigachad: gigachadCount,
        chadMrr,
        gigachadMrr,
        unknown: unknownCount,
      },
      fetchedAt: new Date().toISOString(),
    })
  } catch (err) {
    console.error('[admin/revenue] Stripe error:', err)
    return NextResponse.json({ error: 'Failed to fetch revenue data' }, { status: 500 })
  }
}
