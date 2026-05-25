import { NextRequest, NextResponse } from 'next/server'
import { createHmac } from 'crypto'
import { createClient } from '@/lib/supabase/server'

function generateUnsubToken(userId: string): string {
  const secret = process.env.UNSUBSCRIBE_SECRET ?? 'ominvo-unsub-secret'
  return createHmac('sha256', secret).update(userId).digest('hex')
}

function verifyToken(uid: string, token: string): boolean {
  return token === generateUnsubToken(uid)
}

export async function GET(request: NextRequest) {
  const { searchParams } = new URL(request.url)
  const uid = searchParams.get('uid')
  const token = searchParams.get('token')
  const base = process.env.NEXT_PUBLIC_APP_URL ?? 'https://ominvo.com'

  if (!uid || !token || !verifyToken(uid, token)) {
    return NextResponse.redirect(`${base}/unsubscribe?status=invalid`)
  }

  return NextResponse.redirect(`${base}/unsubscribe?uid=${uid}&token=${token}`)
}

export async function POST(request: NextRequest) {
  const { uid, token, reason } = await request.json()
  const base = process.env.NEXT_PUBLIC_APP_URL ?? 'https://ominvo.com'

  if (!uid || !token || !verifyToken(uid, token)) {
    return NextResponse.json({ error: 'invalid_token' }, { status: 400 })
  }

  const supabase = await createClient()
  const { error } = await supabase
    .from('users')
    .update({
      email_alerts_enabled: false,
      unsubscribe_reason: reason ?? null,
    })
    .eq('id', uid)

  if (error) {
    return NextResponse.json({ error: 'db_error' }, { status: 500 })
  }

  return NextResponse.json({ success: true })
}
