import { NextResponse } from 'next/server'
import Stripe from 'stripe'
import { createClient } from '@/lib/supabase/server'

const stripe = new Stripe(process.env.STRIPE_SECRET_KEY!, { apiVersion: '2026-04-22.dahlia' })

const CHAD_PRICE_ID = 'price_1TY610CPOWI5XpKQAvE9q38Y'
const GIGACHAD_PRICE_ID = 'price_1TbGYrCPOWI5XpKQaAO0AuUi'
const CHAD_MONTHLY = 30
const GIGACHAD_MONTHLY = 99

export async function GET() {
  // Admin gate — hardcoded email, consistent with existing admin pattern
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()
  if (!user || user.email !== 'nishantaduttaa@gmail.com') {
    return NextResponse.json({ error: 'Forbidden' }, { status: 403 })
  }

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
    let unknownCount = 0

    for (const sub of subscriptions.data) {
      for (const item of sub.items.data) {
        const priceId = item.price.id
        if (priceId === CHAD_PRICE_ID) {
          mrr += CHAD_MONTHLY
          chadCount++
        } else if (priceId === GIGACHAD_PRICE_ID) {
          mrr += GIGACHAD_MONTHLY
          gigachadCount++
        } else {
          // Future-proof: count unknown prices but don't guess the amount
          unknownCount++
        }
      }
    }

    const totalPaying = chadCount + gigachadCount
    const arpu = totalPaying > 0 ? Math.round(mrr / totalPaying) : 0

    return NextResponse.json({
      mrr,
      arpu,
      totalPaying,
      breakdown: {
        chad: chadCount,
        gigachad: gigachadCount,
        unknown: unknownCount,
      },
      fetchedAt: new Date().toISOString(),
    })
  } catch (err) {
    console.error('[admin/revenue] Stripe error:', err)
    return NextResponse.json({ error: 'Failed to fetch revenue data' }, { status: 500 })
  }
}
