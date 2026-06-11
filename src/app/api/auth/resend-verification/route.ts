import { createServerClient } from '@supabase/ssr'
import { cookies } from 'next/headers'
import { NextRequest, NextResponse } from 'next/server'

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

export async function POST(request: NextRequest) {
  let body: unknown
  try {
    body = await request.json()
  } catch {
    return NextResponse.json({ error: 'Invalid request.' }, { status: 400 })
  }

  const b = body as Record<string, unknown>

  const raw = b?.email
  if (typeof raw !== 'string') {
    return NextResponse.json({ error: 'Invalid email address.' }, { status: 400 })
  }
  const email = raw.trim().toLowerCase()
  if (!EMAIL_RE.test(email)) {
    return NextResponse.json({ error: 'Invalid email address.' }, { status: 400 })
  }

  const rawToken = b?.captchaToken
  if (typeof rawToken !== 'string' || rawToken.trim() === '') {
    return NextResponse.json({ error: 'Captcha required.' }, { status: 400 })
  }
  const captchaToken = rawToken.trim()

  const cookieStore = await cookies()
  const supabase = createServerClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!,
    {
      cookies: {
        getAll() {
          return cookieStore.getAll()
        },
        setAll(cookiesToSet) {
          try {
            cookiesToSet.forEach(({ name, value, options }) =>
              cookieStore.set(name, value, options)
            )
          } catch {
            // Route Handler — mutations are safe here
          }
        },
      },
    }
  )

  const { error } = await supabase.auth.resend({
    type: 'signup',
    email,
    options: {
      emailRedirectTo: `${new URL(request.url).origin}/auth/callback`,
      captchaToken,
    },
  })

  if (error) {
    return NextResponse.json({ error: error.message }, { status: 429 })
  }

  return NextResponse.json({ ok: true })
}
