import { NextRequest, NextResponse } from 'next/server'
import { createServiceClient } from '@/lib/supabase/server'
import { requireMember } from '@/lib/auth/require-member'
import { filterTestimonial } from '@/lib/testimonial-filter'
import { insertRiskSignal } from '@/lib/risk-signals'

const VALID_BUSINESS_TYPES = new Set([
  'salons', 'restaurants', 'gyms', 'dental',
  'med spas', 'auto services', 'home services', 'other',
])

export async function POST(req: NextRequest) {
  const auth = await requireMember()
  if (auth.error) {
    return NextResponse.json({ error: auth.error.message }, { status: auth.error.status })
  }

  const body = await req.json().catch(() => null)
  if (!body) return NextResponse.json({ error: 'Invalid request body' }, { status: 400 })

  const { full_name, review_text, business_type, other_business_type } = body

  if (!full_name?.trim()) {
    return NextResponse.json({ error: 'Full name is required' }, { status: 400 })
  }
  if (!review_text?.trim()) {
    return NextResponse.json({ error: 'Review text is required' }, { status: 400 })
  }
  if (!VALID_BUSINESS_TYPES.has(business_type)) {
    return NextResponse.json({ error: 'Invalid business type' }, { status: 400 })
  }
  if (business_type === 'other') {
    if (!other_business_type?.trim()) {
      return NextResponse.json({ error: 'Please specify your business type' }, { status: 400 })
    }
    if (other_business_type.trim().length > 30) {
      return NextResponse.json({ error: 'Business type must be 30 characters or less' }, { status: 400 })
    }
  }

  const filter = filterTestimonial(review_text.trim())
  const status = filter.flagged ? 'flagged' : 'approved'

  const db = createServiceClient()
  const { error: insertError } = await db.from('testimonials').insert({
    business_id: auth.businessId,
    submitted_by_user_id: auth.userId,
    full_name: full_name.trim(),
    review_text: review_text.trim(),
    business_type,
    other_business_type: business_type === 'other' ? other_business_type.trim() : null,
    status,
  })

  if (insertError) {
    console.error('Failed to insert testimonial:', insertError)
    return NextResponse.json({ error: 'Failed to submit testimonial' }, { status: 500 })
  }

  if (status === 'flagged') {
    await insertRiskSignal({
      businessId: auth.businessId,
      signalType: 'spam_testimonial',
      severity: 'medium',
      payload: { reason: filter.reason ?? 'unknown' },
    })
  }

  return NextResponse.json({ success: true, status })
}
