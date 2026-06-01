import { createClient } from '@supabase/supabase-js'
import { Resend } from 'resend'
import { waitlistBetaEmail } from '@/lib/email/templates/waitlist-beta'
import { waitlistLaunchEmail } from '@/lib/email/templates/waitlist-launch'

// Basic email shape check — not a full RFC validator, just rejects obvious garbage
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

const MAX_LENGTHS = {
  email: 254,
  name: 100,
  business_name: 200,
  business_type: 50,
  referral_source: 500,
} as const

function clean(input: unknown, max: number): string | null {
  if (typeof input !== 'string') return null
  const trimmed = input.trim()
  if (!trimmed) return null
  if (trimmed.length > max) return null
  return trimmed
}

export async function POST(request: Request) {
  try {
    const body = await request.json()
    const {
      email: rawEmail,
      name: rawName,
      business_name: rawBusinessName,
      business_type: rawBusinessType,
      referral_source: rawReferralSource,
    } = body

    // Email required + format + length
    if (typeof rawEmail !== 'string' || rawEmail.trim() === '') {
      return Response.json({ error: 'Email is required' }, { status: 400 })
    }
    const email = rawEmail.trim().toLowerCase()
    if (email.length > MAX_LENGTHS.email) {
      return Response.json({ error: 'Email too long' }, { status: 400 })
    }
    if (!EMAIL_RE.test(email)) {
      return Response.json({ error: 'Invalid email format' }, { status: 400 })
    }

    // Optional fields — clean returns null if missing/empty/too long
    const name = rawName !== undefined ? clean(rawName, MAX_LENGTHS.name) : null
    if (rawName !== undefined && name === null) {
      return Response.json({ error: 'Invalid name' }, { status: 400 })
    }

    const business_name = rawBusinessName !== undefined ? clean(rawBusinessName, MAX_LENGTHS.business_name) : null
    if (rawBusinessName !== undefined && business_name === null) {
      return Response.json({ error: 'Invalid business name' }, { status: 400 })
    }

    const business_type = rawBusinessType !== undefined ? clean(rawBusinessType, MAX_LENGTHS.business_type) : null
    if (rawBusinessType !== undefined && business_type === null) {
      return Response.json({ error: 'Invalid business type' }, { status: 400 })
    }

    const referral_source = rawReferralSource !== undefined ? clean(rawReferralSource, MAX_LENGTHS.referral_source) : null
    if (rawReferralSource !== undefined && referral_source === null) {
      return Response.json({ error: 'Invalid referral source' }, { status: 400 })
    }

    const supabase = createClient(
      process.env.NEXT_PUBLIC_SUPABASE_URL!,
      process.env.SUPABASE_SERVICE_ROLE_KEY!,
      { auth: { autoRefreshToken: false, persistSession: false } }
    )

    const { data: existing } = await supabase
      .from('waitlist')
      .select('cohort')
      .ilike('email', email)
      .maybeSingle()

    if (existing) {
      return Response.json({ status: 'already_registered', cohort: existing.cohort })
    }

    const { count } = await supabase
      .from('waitlist')
      .select('*', { count: 'exact', head: true })

    const cohort = (count ?? 0) < 20 ? 'beta' : 'launch'

    const { error: insertError } = await supabase.from('waitlist').insert({
      email,
      ...(name !== null && { name }),
      ...(business_name !== null && { business_name }),
      ...(business_type !== null && { business_type }),
      ...(referral_source !== null && { referral_source }),
      cohort,
    })

    if (insertError) {
      if (insertError.code === '23505') {
        return Response.json({ status: 'already_registered', cohort: 'beta' })
      }
      console.error('Waitlist insert error:', insertError)
      return Response.json({ error: 'Something went wrong' }, { status: 500 })
    }

    try {
      const resend = new Resend(process.env.RESEND_API_KEY)
      const template = cohort === 'beta'
        ? waitlistBetaEmail(name ?? undefined)
        : waitlistLaunchEmail(name ?? undefined)

      await resend.emails.send({
        from: 'Ominvo <alerts@ominvo.com>',
        to: email,
        subject: template.subject,
        html: template.html,
      })
    } catch (emailErr) {
      console.error('Waitlist confirmation email failed:', emailErr)
    }

    return Response.json({ status: 'success', cohort }, { status: 201 })
  } catch (err) {
    console.error('Waitlist handler error:', err)
    return Response.json({ error: 'Something went wrong' }, { status: 500 })
  }
}
