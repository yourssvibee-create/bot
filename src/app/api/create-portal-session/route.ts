import { NextResponse } from 'next/server'
import { createClient } from '@/lib/supabase/server'
import { stripe } from '@/lib/stripe'
import { requireOwnerAnyTier } from '@/lib/auth/owner-check'

export async function POST() {
  const ownerCheck = await requireOwnerAnyTier()
  if (ownerCheck.error) {
    return NextResponse.json({ error: ownerCheck.error.message }, { status: ownerCheck.error.status })
  }

  const supabase = await createClient()

  const { data: businessRow, error: businessError } = await supabase
    .from('businesses')
    .select('stripe_customer_id, subscription_tier')
    .eq('id', ownerCheck.businessId)
    .single()

  if (businessError || !businessRow) {
    return NextResponse.json({ error: 'business_not_found' }, { status: 500 })
  }

  if (!businessRow.stripe_customer_id) {
    return NextResponse.json(
      {
        error: 'no_billing_account',
        message: 'No billing account on file. This usually means your account was upgraded manually. Contact support to set up billing.',
        retryable: false,
      },
      { status: 400 }
    )
  }

  if (businessRow.subscription_tier === 'noob') {
    return NextResponse.json({ error: 'not_subscribed' }, { status: 400 })
  }

  const appUrl = process.env.NEXT_PUBLIC_APP_URL ?? 'https://ominvo.com'

  try {
    const session = await stripe.billingPortal.sessions.create({
      customer: businessRow.stripe_customer_id,
      return_url: `${appUrl}/settings`,
    })

    return NextResponse.json({ url: session.url })
  } catch (err) {
    console.error('Billing portal session error:', err)
    return NextResponse.json(
      { error: 'payment_unavailable', message: 'Payment processing is temporarily unavailable. Please try again in a few minutes.', retryable: true },
      { status: 503 }
    )
  }
}
