import { createClient } from '@supabase/supabase-js'
import { Resend } from 'resend'
import { waitlistBetaEmail } from '@/lib/email/templates/waitlist-beta'
import { waitlistLaunchEmail } from '@/lib/email/templates/waitlist-launch'

// Basic email shape check — not a full RFC validator, just rejects obvious garbage
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
const REF_RE = /^[0-9A-F]{8}$/
const VALID_COUNTRIES = ['US', 'CA', 'UK', 'AU', 'other'] as const
const BETA_ELIGIBLE_COUNTRIES = ['US', 'CA', 'UK', 'AU'] as const

const MAX_LENGTHS = {
  email: 254,
  name: 100,
  business_name: 200,
  business_type: 50,
  referral_source: 500,
  country_other: 100,
  ref: 8,
} as const

function clean(input: unknown, max: number): string | null {
  if (typeof input !== 'string') return null
  const trimmed = input.trim()
  if (!trimmed) return null
  if (trimmed.length > max) return null
  return trimmed
}

function generateReferralCode(): string {
  return crypto.randomUUID().split('-')[0].toUpperCase()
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
      country: rawCountry,
      country_other: rawCountryOther,
      ref: rawRef,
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

    if (typeof rawName !== 'string' || rawName.trim() === '') {
      return Response.json({ error: 'Name is required' }, { status: 400 })
    }
    const name = clean(rawName, MAX_LENGTHS.name)
    if (name === null) {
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

    // Country — required, must be one of the allowed values exactly
    if (typeof rawCountry !== 'string') {
      return Response.json({ error: 'Country is required' }, { status: 400 })
    }
    if (!VALID_COUNTRIES.includes(rawCountry as (typeof VALID_COUNTRIES)[number])) {
      return Response.json({ error: 'Invalid country' }, { status: 400 })
    }
    const country = rawCountry

    let country_other: string | null = null
    if (country === 'other') {
      if (typeof rawCountryOther !== 'string' || rawCountryOther.trim() === '') {
        return Response.json({ error: 'Country name is required when country is Other' }, { status: 400 })
      }
      country_other = clean(rawCountryOther, MAX_LENGTHS.country_other)
      if (country_other === null) {
        return Response.json({ error: 'Invalid country name' }, { status: 400 })
      }
    }
    // When country !== 'other', ignore country_other even if sent (silent drop)

    // Referral code of the referrer — if malformed, silently drop rather than reject the signup
    const referred_by = typeof rawRef === 'string' && REF_RE.test(rawRef) ? rawRef : null

    const supabase = createClient(
      process.env.NEXT_PUBLIC_SUPABASE_URL!,
      process.env.SUPABASE_SERVICE_ROLE_KEY!,
      { auth: { autoRefreshToken: false, persistSession: false } }
    )

    const existingSelect = await supabase
      .from('waitlist')
      .select('cohort, created_at, referral_code')
      .ilike('email', email)
      .maybeSingle()

    if (existingSelect.data) {
      const existing = existingSelect.data
      const { count: existingPosition } = await supabase
        .from('waitlist')
        .select('*', { count: 'exact', head: true })
        .eq('cohort', existing.cohort)
        .lte('created_at', existing.created_at)

      return Response.json({
        status: 'already_registered',
        cohort: existing.cohort,
        position: existingPosition ?? 0,
        referralCode: existing.referral_code ?? null,
      })
    }

    // Cohort logic — beta is limited to beta-eligible countries, and only counts beta-cohort rows
    const isBetaEligibleCountry = (BETA_ELIGIBLE_COUNTRIES as readonly string[]).includes(country)
    let cohort: 'beta' | 'launch'
    let position: number

    if (isBetaEligibleCountry) {
      const { count: betaCount } = await supabase
        .from('waitlist')
        .select('*', { count: 'exact', head: true })
        .eq('cohort', 'beta')
      const betaCountResolved = betaCount ?? 0

      if (betaCountResolved < 20) {
        cohort = 'beta'
        position = betaCountResolved + 1
      } else {
        cohort = 'launch'
        const { count: launchCount } = await supabase
          .from('waitlist')
          .select('*', { count: 'exact', head: true })
          .eq('cohort', 'launch')
        position = (launchCount ?? 0) + 1
      }
    } else {
      cohort = 'launch'
      const { count: launchCount } = await supabase
        .from('waitlist')
        .select('*', { count: 'exact', head: true })
        .eq('cohort', 'launch')
      position = (launchCount ?? 0) + 1
    }

    const buildInsertRow = (referralCode: string) => ({
      email,
      name,
      ...(business_name !== null && { business_name }),
      ...(business_type !== null && { business_type }),
      ...(referral_source !== null && { referral_source }),
      cohort,
      country,
      ...(country === 'other' && country_other !== null && { country_other }),
      referral_code: referralCode,
      ...(referred_by !== null && { referred_by }),
    })

    let referralCode = generateReferralCode()
    let insertError = (await supabase.from('waitlist').insert(buildInsertRow(referralCode))).error

    if (insertError && insertError.code === '23505' && insertError.message?.includes('referral_code')) {
      referralCode = generateReferralCode()
      insertError = (await supabase.from('waitlist').insert(buildInsertRow(referralCode))).error
    }

    if (insertError) {
      if (insertError.code === '23505') {
        if (insertError.message?.includes('referral_code')) {
          console.error('Waitlist insert error: referral code collision persisted after retry', insertError)
          return Response.json({ error: 'Something went wrong' }, { status: 500 })
        }

        // Duplicate email — pre-insert check missed it (race). Re-fetch and return the same shape.
        const raceExisting = await supabase
          .from('waitlist')
          .select('cohort, created_at, referral_code')
          .ilike('email', email)
          .maybeSingle()

        if (raceExisting.data) {
          const existing = raceExisting.data
          const { count: existingPosition } = await supabase
            .from('waitlist')
            .select('*', { count: 'exact', head: true })
            .eq('cohort', existing.cohort)
            .lte('created_at', existing.created_at)

          return Response.json({
            status: 'already_registered',
            cohort: existing.cohort,
            position: existingPosition ?? 0,
            referralCode: existing.referral_code ?? null,
          })
        }

        console.error('Waitlist insert error: 23505 but no existing row found on re-fetch', insertError)
        return Response.json({ error: 'Something went wrong' }, { status: 500 })
      }

      console.error('Waitlist insert error:', insertError)
      return Response.json({ error: 'Something went wrong' }, { status: 500 })
    }

    try {
      const resend = new Resend(process.env.RESEND_API_KEY)
      const template = cohort === 'beta'
        ? waitlistBetaEmail({ name, position, referralCode })
        : waitlistLaunchEmail({ name, position, referralCode })

      await resend.emails.send({
        from: 'Ominvo <alerts@ominvo.com>',
        to: email,
        subject: template.subject,
        html: template.html,
      })
    } catch (emailErr) {
      console.error('Waitlist confirmation email failed:', emailErr)
    }

    return Response.json({ status: 'success', cohort, position, referralCode }, { status: 201 })
  } catch (err) {
    console.error('Waitlist handler error:', err)
    return Response.json({ error: 'Something went wrong' }, { status: 500 })
  }
}
