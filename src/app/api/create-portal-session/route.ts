import { NextResponse } from 'next/server'
import { createClient } from '@/lib/supabase/server'
import { stripe } from '@/lib/stripe'
import { getBusinessContext } from '@/lib/business'

export async function POST() {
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

  const { data: businessRow, error: businessError } = await supabase
    .from('businesses')
    .select('stripe_customer_id, subscription_tier')
    .eq('id', ctx.businessId)
    .single()

  if (businessError || !businessRow) {
    return NextResponse.json({ error: 'business_not_found' }, { status: 500 })
  }

  if (!businessRow.stripe_customer_id) {
    return NextResponse.json({ error: 'no_customer' }, { status: 400 })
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
    return NextResponse.json({ error: 'portal_failed' }, { status: 500 })
  }
}
