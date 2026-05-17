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

        const { error } = await supabase
          .from('users')
          .update({
            subscription_tier: 'chad',
            subscription_status: 'active',
            stripe_customer_id: customerId,
            billing_interval: 'monthly',
          })
          .eq('id', supabaseUserId)

        if (error) {
          console.error('Failed to update user on checkout.session.completed:', error)
        } else {
          console.log(`User ${supabaseUserId} upgraded to Chad`)
        }
        break
      }

      case 'customer.subscription.updated': {
        const subscription = event.data.object as Stripe.Subscription
        const supabaseUserId = subscription.metadata?.supabase_user_id

        if (!supabaseUserId) {
          console.error('No supabase_user_id in subscription metadata')
          break
        }

        const status = subscription.status
        const subscriptionStatus =
          status === 'active' ? 'active'
          : status === 'past_due' ? 'past_due'
          : status === 'canceled' ? 'inactive'
          : 'inactive'

        const { error } = await supabase
          .from('users')
          .update({ subscription_status: subscriptionStatus })
          .eq('id', supabaseUserId)

        if (error) {
          console.error('Failed to update subscription status:', error)
        } else {
          console.log(`User ${supabaseUserId} subscription status → ${subscriptionStatus}`)
        }
        break
      }

      case 'customer.subscription.deleted': {
        const subscription = event.data.object as Stripe.Subscription
        const supabaseUserId = subscription.metadata?.supabase_user_id

        if (!supabaseUserId) {
          console.error('No supabase_user_id in subscription metadata')
          break
        }

        const { error } = await supabase
          .from('users')
          .update({
            subscription_tier: 'noob',
            subscription_status: 'inactive',
          })
          .eq('id', supabaseUserId)

        if (error) {
          console.error('Failed to downgrade user on subscription.deleted:', error)
        } else {
          console.log(`User ${supabaseUserId} downgraded to Noob`)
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
