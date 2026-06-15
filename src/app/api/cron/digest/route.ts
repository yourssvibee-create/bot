import { Resend } from 'resend'
import { createServiceClient } from '@/lib/supabase/server'
import { buildDigestEmail } from '@/lib/email/digest'

export const dynamic = 'force-dynamic'

const resend = new Resend(process.env.RESEND_API_KEY)

const DAY_NAMES = ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']

export async function GET(request: Request) {
  const authHeader = request.headers.get('authorization')
  if (authHeader !== `Bearer ${process.env.CRON_SECRET}`) {
    return new Response('Unauthorized', { status: 401 })
  }

  const db = createServiceClient()
  const now = new Date()
  const currentUTCHour = now.getUTCHours()
  const currentDayName = DAY_NAMES[now.getUTCDay()]
  const currentHourStr = `${String(currentUTCHour).padStart(2, '0')}:00`

  let sent = 0
  let skipped = 0
  const errors: string[] = []

  // Daily: preference='daily', hour matches
  const { data: dailyUsers } = await db
    .from('users')
    .select('id, email, email_alert_filter')
    .eq('email_alerts_enabled', true)
    .eq('email_digest_preference', 'daily')
    .eq('email_digest_time', currentHourStr)

  // Weekly: preference='weekly', hour AND day match
  const { data: weeklyUsers } = await db
    .from('users')
    .select('id, email, email_alert_filter')
    .eq('email_alerts_enabled', true)
    .eq('email_digest_preference', 'weekly')
    .eq('email_digest_time', currentHourStr)
    .eq('email_digest_day', currentDayName)

  type UserRow = { id: string; email: string; email_alert_filter: string; period: 'daily' | 'weekly' }

  const allUsers: UserRow[] = [
    ...((dailyUsers ?? []) as Omit<UserRow, 'period'>[]).map((u) => ({ ...u, period: 'daily' as const })),
    ...((weeklyUsers ?? []) as Omit<UserRow, 'period'>[]).map((u) => ({ ...u, period: 'weekly' as const })),
  ]

  for (const user of allUsers) {
    try {
      // Resolve owner membership
      const { data: membership } = await db
        .from('business_members')
        .select('business_id')
        .eq('user_id', user.id)
        .eq('role', 'owner')
        .maybeSingle()

      if (!membership?.business_id) {
        skipped++
        continue
      }

      // Verify tier is chad or gigachad
      const { data: business } = await db
        .from('businesses')
        .select('id, name, subscription_tier')
        .eq('id', membership.business_id)
        .in('subscription_tier', ['chad', 'gigachad'])
        .maybeSingle()

      if (!business) {
        skipped++
        continue
      }

      // Review window: 24h for daily, 7d for weekly
      const windowStart = new Date(now)
      if (user.period === 'daily') {
        windowStart.setUTCHours(windowStart.getUTCHours() - 24)
      } else {
        windowStart.setUTCDate(windowStart.getUTCDate() - 7)
      }

      // Fetch reviews, apply email_alert_filter
      let reviewsQuery = db
        .from('reviews')
        .select('reviewer_name, rating, review_text, created_at')
        .eq('business_id', business.id)
        .gte('created_at', windowStart.toISOString())
        .order('created_at', { ascending: false })

      if ((user.email_alert_filter as string) === 'bad_only') {
        reviewsQuery = reviewsQuery.lte('rating', 3)
      }

      const { data: reviews } = await reviewsQuery

      if (!reviews || reviews.length === 0) {
        skipped++
        continue
      }

      const { subject, html } = buildDigestEmail({
        businessName: (business.name as string | null) ?? 'Your Business',
        userEmail: user.email,
        period: user.period,
        reviews: reviews.map((r) => ({
          reviewer_name: (r.reviewer_name as string | null) ?? 'Anonymous',
          rating: r.rating as number,
          review_text: r.review_text as string | null,
          created_at: r.created_at as string,
        })),
      })

      const { error: emailError } = await resend.emails.send({
        from: 'Ominvo <alerts@ominvo.com>',
        to: user.email,
        replyTo: 'support@ominvo.com',
        subject,
        html,
      })

      if (emailError) {
        errors.push(`${user.id}: ${emailError.message}`)
        continue
      }

      sent++
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err)
      errors.push(`${user.id}: ${msg}`)
    }
  }

  return Response.json({ ok: true, sent, skipped, errors })
}
