import { NextRequest, NextResponse } from 'next/server'
import { randomBytes } from 'node:crypto'
import { createClient } from '@/lib/supabase/server'
import { getBusinessContext } from '@/lib/business'

export const runtime = 'nodejs'

const GBP_CALLBACK_URI = 'https://ominvo.com/api/gbp/callback'

export async function GET(request: NextRequest) {
  const { origin } = new URL(request.url)
  const supabase = await createClient()

  const {
    data: { user },
  } = await supabase.auth.getUser()

  if (!user) {
    return NextResponse.redirect(`${origin}/login?redirectTo=/reviews`)
  }

  const ctx = await getBusinessContext(supabase)
  if (!ctx || ctx.role !== 'owner') {
    return NextResponse.redirect(`${origin}/reviews?gbp=no_business`)
  }

  const clientId = process.env.GOOGLE_GBP_CLIENT_ID
  if (!clientId) {
    return NextResponse.json({ error: 'GBP not configured' }, { status: 500 })
  }

  const nonce = randomBytes(32).toString('hex')

  const params = new URLSearchParams({
    client_id: clientId,
    redirect_uri: GBP_CALLBACK_URI,
    response_type: 'code',
    scope: 'https://www.googleapis.com/auth/business.manage',
    access_type: 'offline',
    prompt: 'consent',
    state: nonce,
    include_granted_scopes: 'false',
  })

  const response = NextResponse.redirect(
    `https://accounts.google.com/o/oauth2/v2/auth?${params.toString()}`
  )

  response.cookies.set('gbp_oauth_state', `${nonce}:${ctx.businessId}`, {
    httpOnly: true,
    secure: true,
    sameSite: 'lax',
    path: '/',
    maxAge: 600,
  })

  return response
}
