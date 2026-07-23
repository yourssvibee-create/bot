'use client'

import { useState, useEffect, useRef } from 'react'
import { Mail, CheckCircle2 } from 'lucide-react'
import { Turnstile, TurnstileInstance } from '@marsidev/react-turnstile'
import { createClient } from '@/lib/supabase/client'
import ReferralShareCard from '@/components/refer/ReferralShareCard'

type ResendState = 'idle' | 'loading' | 'sent' | 'error' | 'verified'

export default function CheckEmailClient({ email, redirectTo, referralCode }: { email: string; redirectTo?: string; referralCode?: string | null }) {
  const [state, setState] = useState<ResendState>('idle')
  const [errorMsg, setErrorMsg] = useState('')
  const [cooldown, setCooldown] = useState(0)
  const [captchaToken, setCaptchaToken] = useState<string | null>(null)
  const turnstileRef = useRef<TurnstileInstance | null>(null)

  const siteKey = process.env.NEXT_PUBLIC_TURNSTILE_SITE_KEY ?? ''

  // Cooldown countdown
  useEffect(() => {
    if (cooldown <= 0) return
    const t = setInterval(() => setCooldown((c) => Math.max(0, c - 1)), 1000)
    return () => clearInterval(t)
  }, [cooldown])

  // Auth state: detect when THIS email gets verified.
  // Uses getUser() (server-validated) — never trust getSession()/localStorage alone,
  // because stale tokens from deleted users will pass a client-side check.
  useEffect(() => {
    const supabase = createClient()
    let mounted = true

    const confirmVerified = async () => {
      // Server round-trip: validates the token and returns the real user record
      const { data, error } = await supabase.auth.getUser()
      if (!mounted || error || !data.user) return false

      const u = data.user
      const emailMatches =
        typeof u.email === 'string' &&
        u.email.toLowerCase() === email.toLowerCase()

      if (emailMatches && u.email_confirmed_at) {
        setState('verified')
        setTimeout(() => {
          window.location.href = redirectTo || '/dashboard'
        }, 1500)
        return true
      }
      return false
    }

    // Check once on mount (handles: user verified in another tab, then came back)
    confirmVerified()

    // Live subscription: verification in another tab fires SIGNED_IN / USER_UPDATED here.
    // We never trust the event payload alone — always re-validate via getUser().
    const { data: { subscription } } = supabase.auth.onAuthStateChange(
      (event) => {
        if (!mounted) return
        if (event === 'SIGNED_IN' || event === 'USER_UPDATED' || event === 'TOKEN_REFRESHED') {
          confirmVerified()
        }
      }
    )

    return () => {
      mounted = false
      subscription.unsubscribe()
    }
  }, [email])

  function resetCaptcha() {
    turnstileRef.current?.reset()
    setCaptchaToken(null)
  }

  async function handleResend() {
    if (!captchaToken) {
      setState('error')
      setErrorMsg('Please complete the captcha first.')
      return
    }

    setState('loading')
    setErrorMsg('')

    try {
      const res = await fetch('/api/auth/resend-verification', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, captchaToken }),
      })

      if (!res.ok) {
        const data = await res.json().catch(() => ({}))
        setState('error')
        setErrorMsg(data.error || 'Failed to resend. Please try again.')
        resetCaptcha()
        return
      }

      setState('sent')
      setCooldown(60)
      resetCaptcha()
    } catch {
      setState('error')
      setErrorMsg('Network error. Please try again.')
      resetCaptcha()
    }
  }

  // Verified state — full-card success swap
  if (state === 'verified') {
    return (
      <div className="w-full max-w-sm">
        <div className="rounded-xl border border-white/[0.12] bg-[#161616] px-8 py-10 text-center">
          <div className="mx-auto w-14 h-14 rounded-full bg-green-500/10 border border-green-500/20 flex items-center justify-center mb-6">
            <CheckCircle2 size={28} className="text-green-500" />
          </div>
          <h2 className="font-serif text-2xl font-semibold text-white mb-2">
            Email verified
          </h2>
          <p className="text-gray-400 text-sm">Redirecting you to your dashboard…</p>
        </div>
      </div>
    )
  }

  // Default / idle / loading / sent / error UI
  const buttonText =
    state === 'loading'
      ? 'Resending…'
      : state === 'sent' && cooldown > 0
      ? `Sent — resend in ${cooldown}s`
      : state === 'error'
      ? 'Try again'
      : 'Resend verification email'

  const buttonDisabled =
    state === 'loading' ||
    (state === 'sent' && cooldown > 0) ||
    !captchaToken

  return (
    <div className="w-full max-w-sm">
      <div className="rounded-xl border border-white/[0.12] bg-[#161616] px-8 py-10">
        {/* Mail icon */}
        <div className="mx-auto w-14 h-14 rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/20 flex items-center justify-center mb-6">
          <Mail size={24} className="text-[#F5B84B]" />
        </div>

        <h2 className="font-serif text-2xl font-semibold text-white text-center mb-3">
          Check your email
        </h2>

        <p className="text-gray-400 text-sm text-center">
          We sent a verification link to
        </p>
        <p className="text-white font-medium text-center break-all mb-4">
          {email}
        </p>

        <p className="text-gray-500 text-xs text-center mb-6">
          Click the link in that email to verify your account and finish signing in.
          The link expires in 24 hours.
        </p>

        {/* Turnstile captcha */}
        <div className="flex justify-center mb-4">
          <Turnstile
            ref={turnstileRef}
            siteKey={siteKey}
            onSuccess={(token) => setCaptchaToken(token)}
            onError={() => setCaptchaToken(null)}
            onExpire={() => setCaptchaToken(null)}
            options={{ theme: 'dark', size: 'normal' }}
          />
        </div>

        {/* Resend button */}
        <button
          type="button"
          onClick={handleResend}
          disabled={buttonDisabled}
          className="w-full rounded-lg border border-white/30 bg-transparent text-white font-medium text-sm px-4 py-3 hover:bg-white/5 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {buttonText}
        </button>

        {state === 'sent' && (
          <p className="mt-3 text-green-400 text-sm text-center">
            ✓ New link sent. Please check your inbox.
          </p>
        )}

        {state === 'error' && (
          <p role="alert" className="mt-3 text-red-400 text-sm text-center">
            {errorMsg}
          </p>
        )}

        {/* Divider + back link */}
        <div className="mt-6 pt-6 border-t border-white/[0.12]">
          <p className="text-gray-500 text-xs text-center mb-2">
            Wrong email address?
          </p>
          <a
            href="/signup"
            className="block text-white font-medium text-sm text-center hover:underline"
          >
            ← Sign up again
          </a>
        </div>

        {referralCode && (
          <div className="mt-6 pt-6 border-t border-white/[0.12]">
            <p className="text-xs uppercase tracking-widest text-gray-500 text-center mb-4">
              While you&apos;re here
            </p>
            <ReferralShareCard code={referralCode} referrals={0} discount={0} flush />
          </div>
        )}
      </div>

      {/* Help text */}
      <p className="mt-6 text-gray-500 text-xs text-center">
        Didn&apos;t get the email? Check your spam folder or try resending. Still stuck?{' '}
        <a href="/help" className="underline hover:text-gray-400">
          Help Center
        </a>
      </p>
    </div>
  )
}
