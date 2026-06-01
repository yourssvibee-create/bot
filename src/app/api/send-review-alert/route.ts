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

  // Parse and validate body — all fields required, no fake defaults
  let body: Record<string, unknown>
  try {
    body = await request.json()
  } catch {
    return NextResponse.json({ error: 'Invalid request body' }, { status: 400 })
  }

  const reviewerName = body.reviewerName
  const rating = body.rating
  const reviewText = body.reviewText

  if (typeof reviewerName !== 'string' || !reviewerName.trim()) {
    return NextResponse.json({ error: 'reviewerName is required' }, { status: 400 })
  }
  if (typeof rating !== 'number' || !Number.isInteger(rating) || rating < 1 || rating > 5) {
    return NextResponse.json({ error: 'rating must be an integer 1-5' }, { status: 400 })
  }
  if (typeof reviewText !== 'string' || !reviewText.trim()) {
    return NextResponse.json({ error: 'reviewText is required' }, { status: 400 })
  }

  // Bound the inputs — reviews shouldn't be book-length, names shouldn't be paragraphs
  if (reviewerName.length > 200) {
    return NextResponse.json({ error: 'reviewerName too long' }, { status: 400 })
  }
  if (reviewText.length > 5000) {
    return NextResponse.json({ error: 'reviewText too long' }, { status: 400 })
  }

  try {
    const { data: businessRow } = await supabase
      .from('businesses')
      .select('name')
      .eq('id', ctx.businessId)
      .single()

    const businessName = businessRow?.name || 'Your Business'
    const userId = user.id
    const unsubscribeUrl = `${process.env.NEXT_PUBLIC_APP_URL}/unsubscribe?uid=${userId}&token=${generateUnsubToken(userId)}`

    const { subject, html, text } = newReviewAlertEmail({
      businessName,
      reviewerName: reviewerName.trim(),
      rating,
      reviewText: reviewText.trim(),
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
