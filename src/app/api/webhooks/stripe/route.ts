import { NextRequest, NextResponse } from 'next/server'
import { stripe } from '@/lib/stripe'
import { createClient } from '@supabase/supabase-js'
import Stripe from 'stripe'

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
  [process.env.STRIPE_CHAD_ANNUAL_PRICE_ID ?? '']: 'chad',
  [process.env.STRIPE_GIGACHAD_ANNUAL_PRICE_ID ?? '']: 'gigachad',
}

type SupabaseAdminClient = ReturnType<typeof getSupabaseAdmin>

/**
 * Resolves a Stripe checkout session's supabase_user_id metadata to the user's business_id.
 * Returns null if user has no business membership.
 */
async function getBusinessIdForUser(
  supabase: SupabaseAdminClient,
  userId: string
): Promise<string | null> {
  const { data, error } = await supabase
    .from('business_members')
    .select('business_id')
    .eq('user_id', userId)
    .single()
  if (error || !data) return null
  return data.business_id as string
}

/**
 * Looks up a business by its stripe_customer_id.
 */
async function getBusinessByStripeCustomer(
  supabase: SupabaseAdminClient,
  customerId: string
): Promise<{ id: string; subscription_tier: string } | null> {
  const { data, error } = await supabase
    .from('businesses')
    .select('id, subscription_tier')
    .eq('stripe_customer_id', customerId)
    .single()
  if (error || !data) return null
  return data as { id: string; subscription_tier: string }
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

        // Find this user's business
        const businessId = await getBusinessIdForUser(supabase, supabaseUserId)
        if (!businessId) {
          console.error('No business found for user:', supabaseUserId)
          break
        }

        if (session.mode === 'payment' && session.metadata?.tier === 'lifetime') {
          const { data: currentBusiness } = await supabase
            .from('businesses')
            .select('subscription_tier')
            .eq('id', businessId)
            .single()
          const fromTier = currentBusiness?.subscription_tier ?? null

          const { error: lifetimeError } = await supabase
            .from('businesses')
            .update({
              subscription_tier: 'lifetime',
              subscription_status: 'active',
            })
            .eq('id', businessId)

          if (lifetimeError) {
            console.error('Failed to update business on lifetime checkout:', lifetimeError)
          } else {
            console.log(`Business ${businessId} upgraded to lifetime`)
            await supabase.from('tier_history').insert({
              user_id: supabaseUserId,
              business_id: businessId,
              from_tier: fromTier,
              to_tier: 'lifetime',
              changed_by: 'stripe_webhook',
            })
          }
          break
        }

        const subscriptionId = session.subscription as string
        const stripeSubscription = await stripe.subscriptions.retrieve(subscriptionId)
        const priceId = stripeSubscription.items.data[0]?.price.id ?? ''
        const newTier = TIER_MAP[priceId] ?? 'chad'

        // Get current tier from businesses table for history log
        const { data: currentBusiness } = await supabase
          .from('businesses')
          .select('subscription_tier')
          .eq('id', businessId)
          .single()
        const fromTier = currentBusiness?.subscription_tier ?? null

        const { error } = await supabase
          .from('businesses')
          .update({
            subscription_tier: newTier,
            subscription_status: 'active',
            stripe_customer_id: customerId,
          })
          .eq('id', businessId)

        if (error) {
          console.error('Failed to update business on checkout.session.completed:', error)
        } else {
          console.log(`Business ${businessId} upgraded to ${newTier}`)
          await supabase.from('tier_history').insert({
            user_id: supabaseUserId,
            business_id: businessId,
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

        const business = await getBusinessByStripeCustomer(supabase, customerId)
        if (!business) {
          console.error('No business found for stripe_customer_id:', customerId)
          break
        }

        const fromTier = business.subscription_tier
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
            .from('businesses')
            .update({ subscription_status: subscriptionStatus, subscription_tier: newTier })
            .eq('id', business.id)

          if (error) {
            console.error('Failed to update business status and tier:', error)
          } else {
            console.log(`Business ${business.id} status → ${subscriptionStatus}, tier → ${newTier}`)

            // INSTANT CUTOFF: if downgrading from gigachad to chad/noob, remove all member rows
            // (Day 23 decision: no grace period)
            if (fromTier === 'gigachad' && newTier !== 'gigachad') {
              const { error: removeError } = await supabase
                .from('business_members')
                .delete()
                .eq('business_id', business.id)
                .eq('role', 'member')
              if (removeError) {
                console.error('Failed to remove members on downgrade:', removeError)
              } else {
                console.log(`Removed all members from business ${business.id} (downgraded from gigachad)`)
              }
            }

            // Log tier change — need a user_id, grab any owner of this business
            const { data: ownerRow } = await supabase
              .from('business_members')
              .select('user_id')
              .eq('business_id', business.id)
              .eq('role', 'owner')
              .single()

            await supabase.from('tier_history').insert({
              user_id: ownerRow?.user_id ?? null,
              business_id: business.id,
              from_tier: fromTier,
              to_tier: newTier,
              changed_by: 'stripe_webhook',
            })
          }
        } else {
          const { error } = await supabase
            .from('businesses')
            .update({ subscription_status: subscriptionStatus })
            .eq('id', business.id)

          if (error) {
            console.error('Failed to update business status:', error)
          } else {
            console.log(`Business ${business.id} status → ${subscriptionStatus}`)
          }
        }
        break
      }

      case 'customer.subscription.deleted': {
        const subscription = event.data.object as Stripe.Subscription
        const customerId = subscription.customer as string

        const business = await getBusinessByStripeCustomer(supabase, customerId)
        if (!business) {
          console.error('No business found for stripe_customer_id:', customerId)
          break
        }

        const fromTier = business.subscription_tier

        const { data: activeSubs } = await stripe.subscriptions.list({
          customer: customerId,
          status: 'active',
          limit: 10,
        })

        if (activeSubs && activeSubs.length > 0) {
          console.log(`Business ${business.id} still has ${activeSubs.length} active subscription(s), skipping downgrade`)
          break
        }

        const { error } = await supabase
          .from('businesses')
          .update({
            subscription_tier: 'noob',
            subscription_status: 'inactive',
          })
          .eq('id', business.id)

        if (error) {
          console.error('Failed to downgrade business on subscription.deleted:', error)
        } else {
          console.log(`Business ${business.id} downgraded to Noob`)

          // INSTANT CUTOFF: if was gigachad, remove all member rows
          if (fromTier === 'gigachad') {
            const { error: removeError } = await supabase
              .from('business_members')
              .delete()
              .eq('business_id', business.id)
              .eq('role', 'member')
            if (removeError) {
              console.error('Failed to remove members on cancellation:', removeError)
            }
          }

          // Log tier history
          const { data: ownerRow } = await supabase
            .from('business_members')
            .select('user_id')
            .eq('business_id', business.id)
            .eq('role', 'owner')
            .single()

          await supabase.from('tier_history').insert({
            user_id: ownerRow?.user_id ?? null,
            business_id: business.id,
            from_tier: fromTier,
            to_tier: 'noob',
            changed_by: 'stripe_webhook',
          })
        }
        break
      }

      case 'charge.dispute.created': {
        const dispute = event.data.object as Stripe.Dispute
        const chargeId = typeof dispute.charge === 'string' ? dispute.charge : dispute.charge?.id
        if (!chargeId) {
          console.error('[stripe webhook] dispute missing charge id')
          break
        }
        const charge = await stripe.charges.retrieve(chargeId)
        const customerId = typeof charge.customer === 'string' ? charge.customer : charge.customer?.id
        if (!customerId) {
          console.error('[stripe webhook] charge missing customer id')
          break
        }
        const db = getSupabaseAdmin()
        const { data: business } = await db
          .from('businesses')
          .select('id')
          .eq('stripe_customer_id', customerId)
          .maybeSingle()
        if (!business) {
          console.error('[stripe webhook] no business found for customer', customerId)
          break
        }
        const { error: disputeInsertError } = await db.from('disputes').insert({
          business_id: business.id,
          stripe_dispute_id: dispute.id,
          stripe_charge_id: chargeId,
          amount_cents: dispute.amount,
          currency: dispute.currency,
          reason: dispute.reason,
          status: dispute.status,
        })
        if (disputeInsertError && !disputeInsertError.message.includes('duplicate key')) {
          console.error('[stripe webhook] dispute insert failed:', disputeInsertError.message)
        }
        await db.from('risk_signals').insert({
          business_id: business.id,
          signal_type: 'chargeback',
          severity: 'high',
          payload: { stripe_dispute_id: dispute.id, amount_cents: dispute.amount },
        })
        await db.from('businesses').update({ risk_level: 'red' }).eq('id', business.id)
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
