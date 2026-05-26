import { NextRequest, NextResponse } from 'next/server'
import { stripe } from '@/lib/stripe'
import { createClient } from '@supabase/supabase-js'
import Stripe from 'stripe'

export const config = {
  api: {
    bodyParser: false,
  },
}

function getSupabaseAdmin() {
  const url = process.env.NEXT_PUBLIC_SUPABASE_URL
  const key = process.env.SUPABASE_SERVICE_ROLE_KEY
  if (!url || !key) throw new Error('Supabase admin env vars not set')
  return createClient(url, key, {
    auth: { autoRefreshToken: false, persistSession: false },
  })
}

const TIER_MAP: Record<string, string> = {
  [process.env.STRIPE_CHAD_PRICE_ID ?? '']: 'chad',
  [process.env.STRIPE_GIGACHAD_PRICE_ID ?? '']: 'gigachad',
}

export async function POST(req: NextRequest) {
  const rawBody = await req.text()
  const signature = req.headers.get('stripe-signature')
  const webhookSecret = process.env.STRIPE_WEBHOOK_SECRET

  if (!signature || !webhookSecret) {
    console.error('Missing stripe-signature or STRIPE_WEBHOOK_SECRET')
    return NextResponse.json({ error: 'missing_signature' }, { status: 400 })
  }

  let event: Stripe.Event
  try {
    event = stripe.webhooks.constructEvent(rawBody, signature, webhookSecret)
  } catch (err) {
    console.error('Webhook signature verification failed:', err)
    return NextResponse.json({ error: 'invalid_signature' }, { status: 400 })
  }

  const supabase = getSupabaseAdmin()

  try {
    switch (event.type) {
      case 'checkout.session.completed': {
        const session = event.data.object as Stripe.Checkout.Session
        const supabaseUserId = session.metadata?.supabase_user_id
        const customerId = session.customer as string

        if (!supabaseUserId) {
          console.error('No supabase_user_id in checkout session metadata')
          break
        }

        const subscriptionId = session.subscription as string
        const stripeSubscription = await stripe.subscriptions.retrieve(subscriptionId)
        const priceId = stripeSubscription.items.data[0]?.price.id ?? ''
        const newTier = TIER_MAP[priceId] ?? 'chad'

        const { data: currentUser } = await supabase
          .from('users')
          .select('subscription_tier')
          .eq('id', supabaseUserId)
          .single()
        const fromTier = currentUser?.subscription_tier ?? null

        const { error } = await supabase
          .from('users')
          .update({
            subscription_tier: newTier,
            subscription_status: 'active',
            stripe_customer_id: customerId,
            billing_interval: 'monthly',
          })
          .eq('id', supabaseUserId)

        if (error) {
          console.error('Failed to update user on checkout.session.completed:', error)
        } else {
          console.log(`User ${supabaseUserId} upgraded to ${newTier}`)
          await supabase.from('tier_history').insert({
            user_id: supabaseUserId,
            from_tier: fromTier,
            to_tier: newTier,
            changed_by: 'stripe_webhook',
          })
        }
        break
      }

      case 'customer.subscription.updated': {
        const subscription = event.data.object as Stripe.Subscription
        const customerId = subscription.customer as string

        const { data: userData, error: lookupError } = await supabase
          .from('users')
          .select('id')
          .eq('stripe_customer_id', customerId)
          .single()

        if (lookupError || !userData) {
          console.error('No user found for stripe_customer_id:', customerId)
          break
        }

        const { data: currentUser } = await supabase
          .from('users')
          .select('subscription_tier')
          .eq('id', userData.id)
          .single()
        const fromTier = currentUser?.subscription_tier ?? null

        const priceId = subscription.items.data[0]?.price.id ?? ''
        const newTier = TIER_MAP[priceId] ?? null

        const status = subscription.status
        const subscriptionStatus =
          status === 'active' ? 'active'
          : status === 'past_due' ? 'past_due'
          : status === 'canceled' ? 'inactive'
          : 'inactive'

        if (status === 'active' && newTier !== null && newTier !== fromTier) {
          const { error } = await supabase
            .from('users')
            .update({ subscription_status: subscriptionStatus, subscription_tier: newTier })
            .eq('id', userData.id)

          if (error) {
            console.error('Failed to update subscription status and tier:', error)
          } else {
            console.log(`User ${userData.id} subscription status → ${subscriptionStatus}, tier → ${newTier}`)
            await supabase.from('tier_history').insert({
              user_id: userData.id,
              from_tier: fromTier,
              to_tier: newTier,
              changed_by: 'stripe_webhook',
            })
          }
        } else {
          const { error } = await supabase
            .from('users')
            .update({ subscription_status: subscriptionStatus })
            .eq('id', userData.id)

          if (error) {
            console.error('Failed to update subscription status:', error)
          } else {
            console.log(`User ${userData.id} subscription status → ${subscriptionStatus}`)
          }
        }
        break
      }

      case 'customer.subscription.deleted': {
        const subscription = event.data.object as Stripe.Subscription
        const customerId = subscription.customer as string

        const { data: userData, error: lookupError } = await supabase
          .from('users')
          .select('id')
          .eq('stripe_customer_id', customerId)
          .single()

        if (lookupError || !userData) {
          console.error('No user found for stripe_customer_id:', customerId)
          break
        }

        const { data: currentUser } = await supabase
          .from('users')
          .select('subscription_tier')
          .eq('id', userData.id)
          .single()
        const fromTier = currentUser?.subscription_tier ?? null

        const { data: activeSubs } = await stripe.subscriptions.list({
          customer: customerId,
          status: 'active',
          limit: 10,
        })

        if (activeSubs && activeSubs.length > 0) {
          console.log(`User ${userData.id} still has ${activeSubs.length} active subscription(s), skipping downgrade`)
          break
        }

        const { error } = await supabase
          .from('users')
          .update({
            subscription_tier: 'noob',
            subscription_status: 'inactive',
          })
          .eq('id', userData.id)

        if (error) {
          console.error('Failed to downgrade user on subscription.deleted:', error)
        } else {
          console.log(`User ${userData.id} downgraded to Noob`)
          await supabase.from('tier_history').insert({
            user_id: userData.id,
            from_tier: fromTier,
            to_tier: 'noob',
            changed_by: 'stripe_webhook',
          })
        }
        break
      }

      default:
        console.log(`Unhandled event type: ${event.type}`)
    }
  } catch (err) {
    console.error('Webhook handler error:', err)
    return NextResponse.json({ error: 'handler_error' }, { status: 500 })
  }

  return NextResponse.json({ received: true }, { status: 200 })
}
