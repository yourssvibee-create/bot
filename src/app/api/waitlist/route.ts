import { createClient } from '@supabase/supabase-js'

export async function POST(request: Request) {
  try {
    const body = await request.json()
    const { email, name, business_name, business_type, referral_source } = body

    if (!email || typeof email !== 'string' || email.trim() === '') {
      return Response.json({ error: 'Email is required' }, { status: 400 })
    }

    const supabase = createClient(
      process.env.NEXT_PUBLIC_SUPABASE_URL!,
      process.env.SUPABASE_SERVICE_ROLE_KEY!,
      { auth: { autoRefreshToken: false, persistSession: false } }
    )

    const { data: existing } = await supabase
      .from('waitlist')
      .select('cohort')
      .ilike('email', email.trim())
      .maybeSingle()

    if (existing) {
      return Response.json({ status: 'already_registered', cohort: existing.cohort })
    }

    const { count } = await supabase
      .from('waitlist')
      .select('*', { count: 'exact', head: true })

    const cohort = (count ?? 0) < 20 ? 'beta' : 'launch'

    const { error: insertError } = await supabase.from('waitlist').insert({
      email: email.trim(),
      ...(name !== undefined && { name }),
      ...(business_name !== undefined && { business_name }),
      ...(business_type !== undefined && { business_type }),
      ...(referral_source !== undefined && { referral_source }),
      cohort,
    })

    if (insertError) {
      if (insertError.code === '23505') {
        return Response.json({ status: 'already_registered', cohort: 'beta' })
      }
      console.error('Waitlist insert error:', insertError)
      return Response.json({ error: 'Something went wrong' }, { status: 500 })
    }

    return Response.json({ status: 'success', cohort }, { status: 201 })
  } catch (err) {
    console.error('Waitlist handler error:', err)
    return Response.json({ error: 'Something went wrong' }, { status: 500 })
  }
}
