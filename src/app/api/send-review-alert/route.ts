import { NextRequest, NextResponse } from 'next/server'
import { Resend } from 'resend'
import { createHmac } from 'crypto'
import { createClient } from '@/lib/supabase/server'
import { newReviewAlertEmail } from '@/lib/email/templates/new-review-alert'
import { getBusinessContext } from '@/lib/business'

function generateUnsubToken(userId: string): string {
  const secret = process.env.UNSUBSCRIBE_SECRET ?? 'ominvo-unsub-secret'
  return createHmac('sha256', secret).update(userId).digest('hex')
}

const resend = new Resend(process.env.RESEND_API_KEY)

export async function POST(request: NextRequest) {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()
  if (!user) return NextResponse.json({ error: 'Unauthorized' }, { status: 401 })

  const ctx = await getBusinessContext(supabase)
  if (!ctx) {
    return NextResponse.json({ error: 'no_business' }, { status: 403 })
  }

  try {
    // Read business name from businesses table
    const { data: businessRow } = await supabase
      .from('businesses')
      .select('name')
      .eq('id', ctx.businessId)
      .single()

    const businessName = businessRow?.name || 'Your Business'

    let body: Record<string, unknown> = {}
    try { body = await request.json() } catch { /* empty body is fine */ }

    const reviewerName = (body.reviewerName as string) || 'James Kowalski'
    const rating = (body.rating as number) || 2
    const reviewText = (body.reviewText as string) || 'Waited 45 minutes past my appointment. The service itself was okay but the time management needs serious work.'
    const userId = user.id
    const unsubscribeUrl = `${process.env.NEXT_PUBLIC_APP_URL}/unsubscribe?uid=${userId}&token=${generateUnsubToken(userId)}`

    const { subject, html, text } = newReviewAlertEmail({
      businessName,
      reviewerName,
      rating,
      reviewText,
      dashboardUrl: `${process.env.NEXT_PUBLIC_APP_URL}/reviews`,
      unsubscribeUrl,
    })

    const { data, error } = await resend.emails.send({
      from: 'Ominvo Alerts <alerts@ominvo.com>',
      to: user.email!,
      replyTo: 'support@ominvo.com',
      subject,
      html,
      text,
    })

    if (error) {
      console.error('Resend error:', error)
      return NextResponse.json({ error: error.message }, { status: 500 })
    }

    return NextResponse.json({ success: true, id: data?.id })
  } catch (err: unknown) {
    const message = err instanceof Error ? err.message : 'Failed to send'
    console.error('Email send error:', err)
    return NextResponse.json({ error: message }, { status: 500 })
  }
}
