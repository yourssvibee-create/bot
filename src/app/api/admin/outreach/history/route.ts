import { NextResponse } from 'next/server'
import { createClient, createServiceClient } from '@/lib/supabase/server'

const ADMIN_EMAIL = 'nishantaduttaa@gmail.com'

export async function GET() {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()

  if (!user || user.email !== ADMIN_EMAIL) {
    return NextResponse.json({ error: 'forbidden' }, { status: 403 })
  }

  try {
    const serviceClient = createServiceClient()
    const { data, error } = await serviceClient
      .from('outreach_generations')
      .select('id, created_at, business_name, star_rating, review_text, email_subject, email_body, sent_at')
      .order('created_at', { ascending: false })
      .limit(20)

    if (error) {
      console.error('Failed to fetch outreach history:', error)
      return NextResponse.json({ error: 'fetch_failed' }, { status: 500 })
    }

    return NextResponse.json({ generations: data ?? [] })
  } catch (err) {
    console.error('Outreach history error:', err)
    return NextResponse.json({ error: 'fetch_failed' }, { status: 500 })
  }
}
