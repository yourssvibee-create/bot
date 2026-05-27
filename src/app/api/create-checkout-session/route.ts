import { NextResponse } from 'next/server'
import { createClient } from '@/lib/supabase/server'
import { stripe } from '@/lib/stripe'

export async function POST(req: Request) {
  let tier = 'chad'
  try {
    const body = await req.json()
    tier = body?.tier ?? 'chad'
  } catch {
    // no body or non-JSON — default to chad
  }

  if (tier !== 'chad' && tier !== 'gigachad') {
    return Response.json({ error: 'Invalid tier' }, { status: 400 })
  }

  const supabase = await createClient()
  const {
    data: { user },
    error: authError,
  } = await supabase.auth.getUser()

  if (authError || !user) {
    return NextResponse.json({ error: 'unauthorized' }, { status: 401 })
  }

  const priceId = tier === 'gigachad'
    ? process.env.STRIPE_GIGACHAD_PRICE_ID!
    : process.env.STRIPE_CHAD_PRICE_ID!

  if (!priceId) {
    console.error(`STRIPE_${tier.toUpperCase()}_PRICE_ID is not set`)
    return NextResponse.json({ error: 'server_misconfigured' }, { status: 500 })
  }

  const { data: userRow, error: userError } = await supabase
    .from('users')
    .select('stripe_customer_id, subscription_tier, subscription_status, email')
    .eq('id', user.id)
    .single()

  if (userError || !userRow) {
    console.error('Failed to load user row:', userError)
    return NextResponse.json({ error: 'user_not_found' }, { status: 500 })
  }

  const already_subscribed =
    userRow.subscription_tier === tier &&
    userRow.subscription_status === 'active'

  if (already_subscribed) {
    return Response.json({ error: `already_subscribed_${tier}` }, { status: 400 })
  }

  let customerId = userRow.stripe_customer_id

  if (!customerId) {
    const customer = await stripe.customers.create({
      email: userRow.email ?? user.email,
      metadata: { supabase_user_id: user.id },
    })
    customerId = customer.id

    const { error: updateError } = await supabase
      .from('users')
      .update({ stripe_customer_id: customerId })
      .eq('id', user.id)

    if (updateError) {
      console.error('Failed to persist stripe_customer_id:', updateError)
    }
  }

  const appUrl = process.env.NEXT_PUBLIC_APP_URL ?? 'https://ominvo.com'

  try {
    const session = await stripe.checkout.sessions.create({
      mode: 'subscription',
      customer: customerId,
      line_items: [{ price: priceId, quantity: 1 }],
      success_url: `${appUrl}/settings?upgraded=true`,
      cancel_url: `${appUrl}/settings`,
      metadata: { supabase_user_id: user.id },
      subscription_data: {
        metadata: { supabase_user_id: user.id },
      },
      allow_promotion_codes: true,
    })

    if (!session.url) {
      console.error('Checkout session created but no URL returned')
      return NextResponse.json({ error: 'no_session_url' }, { status: 500 })
    }

    return NextResponse.json({ url: session.url })
  } catch (err) {
    console.error('Stripe checkout session error:', err)
    return NextResponse.json({ error: 'checkout_failed' }, { status: 500 })
  }
}
