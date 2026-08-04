import { Resend } from 'resend'
import { createServiceClient } from '@/lib/supabase/server'
import { buildMonthlyReportEmail } from '@/lib/email/monthly-report'

export const dynamic = 'force-dynamic'

const resend = new Resend(process.env.RESEND_API_KEY)

export async function GET(request: Request) {
  const authHeader = request.headers.get('authorization')
  if (authHeader !== `Bearer ${process.env.CRON_SECRET}`) {
    return new Response('Unauthorized', { status: 401 })
  }

  const db = createServiceClient()

  // Compute last full calendar month window (UTC)
  const now = new Date()
  const startOfLastMonth = new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth() - 1, 1))
  const startOfCurrentMonth = new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), 1))
  const monthLabel = startOfLastMonth.toLocaleString('en-US', {
    month: 'long',
    year: 'numeric',
    timeZone: 'UTC',
  })

  // Fetch all GigaChad businesses
  const { data: businesses, error: bizError } = await db
    .from('businesses')
    .select('id, name')
    .eq('subscription_tier', 'gigachad')
    .eq('email_monthly_report', true)

  if (bizError || !businesses) {
    console.error('monthly-report cron: failed to fetch businesses', bizError)
    return Response.json({ ok: false, error: 'Failed to fetch businesses' }, { status: 500 })
  }

  let sent = 0
  const errors: string[] = []

  for (const business of businesses) {
    try {
      const businessId = business.id as string
      const businessName = (business.name as string | null) ?? 'Your Business'

      // Resolve owner: business_members where role = 'owner'
      const { data: ownerMember } = await db
        .from('business_members')
        .select('user_id')
        .eq('business_id', businessId)
        .eq('role', 'owner')
        .maybeSingle()

      if (!ownerMember?.user_id) {
        errors.push(`${businessId}: no owner found in business_members`)
        continue
      }

      // Look up owner email via auth admin (bypasses RLS)
      const { data: ownerAuthData } = await db.auth.admin.getUserById(
        ownerMember.user_id as string
      )
      const ownerEmail = ownerAuthData?.user?.email
      if (!ownerEmail) {
        errors.push(`${businessId}: could not resolve owner email`)
        continue
      }

      // Count AI replies generated in last calendar month
      const { count: aiRepliesCount } = await db
        .from('ai_responses')
        .select('id', { count: 'exact', head: true })
        .eq('business_id', businessId)
        .gte('created_at', startOfLastMonth.toISOString())
        .lt('created_at', startOfCurrentMonth.toISOString())

      // Fetch the month's reviews for this business (by review_date, not created_at)
      const { data: monthReviews } = await db
        .from('reviews')
        .select('rating, is_replied')
        .eq('business_id', businessId)
        .gte('review_date', startOfLastMonth.toISOString())
        .lt('review_date', startOfCurrentMonth.toISOString())

      const reviews = monthReviews ?? []
      const reviewsCount = reviews.length

      const ratings = reviews
        .map((r) => r.rating as number | null)
        .filter((r): r is number => r !== null)
      const avgStar =
        reviewsCount === 0 || ratings.length === 0
          ? null
          : Math.round((ratings.reduce((sum, r) => sum + r, 0) / ratings.length) * 10) / 10

      const repliedCount = reviews.filter((r) => r.is_replied === true).length
      const responseRate =
        reviewsCount === 0 ? null : Math.round((100 * repliedCount) / reviewsCount)

      const stats = {
        reviews: reviewsCount,
        avgStar,
        aiReplies: aiRepliesCount ?? 0,
        responseRate,
      }

      const { subject, html } = buildMonthlyReportEmail({ businessName, monthLabel, stats })

      const { error: emailError } = await resend.emails.send({
        from: 'Ominvo <alerts@ominvo.com>',
        to: ownerEmail,
        replyTo: 'support@ominvo.com',
        subject,
        html,
      })

      if (emailError) {
        errors.push(`${businessId}: resend error — ${emailError.message}`)
        continue
      }

      sent++
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err)
      errors.push(`${business.id as string}: ${msg}`)
    }
  }

  return Response.json({ ok: true, sent, errors })
}
