import { NextResponse } from 'next/server'
import { createClient } from '@/lib/supabase/server'
import { stripe } from '@/lib/stripe'
import { getBusinessContext } from '@/lib/business'

export async function POST(req: Request) {
  let tier = 'chad'
  let billingInterval = 'monthly'
  try {
    const body = await req.json()
    tier = body?.tier ?? 'chad'
    billingInterval = body?.billingInterval ?? 'monthly'
  } catch {
    // no body or non-JSON — defaults apply
  }

  if (tier !== 'chad' && tier !== 'gigachad') {
    return Response.json({ error: 'Invalid tier' }, { status: 400 })
  }

  if (billingInterval !== 'monthly' && billingInterval !== 'annual') {
    return Response.json({ error: 'Invalid billingInterval' }, { status: 400 })
  }

  const supabase = await createClient()
  const {
    data: { user },
    error: authError,
  } = await supabase.auth.getUser()

  if (authError || !user) {
    return NextResponse.json({ error: 'unauthorized' }, { status: 401 })
  }

  const ctx = await getBusinessContext(supabase)
  if (!ctx) {
    return NextResponse.json({ error: 'no_business' }, { status: 403 })
  }

  const priceIdMap: Record<string, string | undefined> = {
    'chad-monthly': process.env.STRIPE_CHAD_PRICE_ID,
    'chad-annual': process.env.STRIPE_CHAD_ANNUAL_PRICE_ID,
    'gigachad-monthly': process.env.STRIPE_GIGACHAD_PRICE_ID,
    'gigachad-annual': process.env.STRIPE_GIGACHAD_ANNUAL_PRICE_ID,
  }
  const priceId = priceIdMap[`${tier}-${billingInterval}`]

  if (!priceId) {
    console.error(`Price ID not configured for ${tier}/${billingInterval}`)
    return NextResponse.json({ error: 'server_misconfigured' }, { status: 500 })
  }

  const { data: businessRow, error: businessError } = await supabase
    .from('businesses')
    .select('stripe_customer_id, subscription_tier, subscription_status')
    .eq('id', ctx.businessId)
    .single()

  if (businessError || !businessRow) {
    console.error('Failed to load business row:', businessError)
    return NextResponse.json({ error: 'business_not_found' }, { status: 500 })
  }

  const already_subscribed =
    businessRow.subscription_tier === tier &&
    businessRow.subscription_status === 'active'

  if (already_subscribed) {
    return Response.json({ error: `already_subscribed_${tier}` }, { status: 400 })
  }

  let customerId = businessRow.stripe_customer_id

  if (!customerId) {
    const customer = await stripe.customers.create({
      email: user.email,
      metadata: {
        supabase_user_id: user.id,
        business_id: ctx.businessId,
      },
    })
    customerId = customer.id

    const { error: updateError } = await supabase
      .from('businesses')
      .update({ stripe_customer_id: customerId })
      .eq('id', ctx.businessId)

    if (updateError) {
      console.error('Failed to persist stripe_customer_id to businesses:', updateError)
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
      metadata: {
        supabase_user_id: user.id,
        business_id: ctx.businessId,
      },
      subscription_data: {
        metadata: {
          supabase_user_id: user.id,
          business_id: ctx.businessId,
        },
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
