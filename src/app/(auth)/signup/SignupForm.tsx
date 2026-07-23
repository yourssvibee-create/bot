'use client'

import { useState, useRef } from 'react'
import { useRouter } from 'next/navigation'
import { Eye, EyeOff } from 'lucide-react'
import { Turnstile, TurnstileInstance } from '@marsidev/react-turnstile'
import Link from 'next/link'
import { createClient } from '@/lib/supabase/client'
import * as Sentry from '@sentry/nextjs'
import SignupWarningModal from '@/components/auth/SignupWarningModal'

export default function SignupForm({ redirectTo, referredBy }: { redirectTo?: string; referredBy?: string }) {
  const router = useRouter()
  const [businessName, setBusinessName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [showPassword, setShowPassword] = useState(false)
  const [captchaToken, setCaptchaToken] = useState<string | null>(null)
  const turnstileRef = useRef<TurnstileInstance | null>(null)

  // Warning modal state
  const [showWarningModal, setShowWarningModal] = useState(false)
  const [pendingAttemptId, setPendingAttemptId] = useState<string | null>(null)
  const [modalLoading, setModalLoading] = useState(false)

  const siteKey = process.env.NEXT_PUBLIC_TURNSTILE_SITE_KEY ?? ''

  function resetCaptcha() {
    turnstileRef.current?.reset()
    setCaptchaToken(null)
  }

  async function runSignup(attemptId: string | null, wasFlagged: boolean) {
    const supabase = createClient()
    const { data: signUpData, error: authError } = await supabase.auth.signUp({
      email,
      password,
      options: {
        captchaToken: captchaToken!,
        emailRedirectTo: redirectTo
          ? `${window.location.origin}/auth/callback?redirectTo=${encodeURIComponent(redirectTo)}`
          : `${window.location.origin}/auth/callback`,
        data: {
          business_name: businessName.trim(),
          ...(referredBy ? { referred_by: referredBy } : {}),
        },
      },
    })

    if (authError) {
      setError(authError.message)
      resetCaptcha()
      return false
    }

    if (signUpData?.user && Array.isArray(signUpData.user.identities) && signUpData.user.identities.length === 0) {
      setError('This email is already registered.')
      resetCaptcha()
      return false
    }

    // Flagged rows already have a terminal outcome (flag_dismissed) — skip complete
    const newUserId = signUpData?.user?.id ?? null
    if (attemptId && newUserId && !wasFlagged) {
      fetch('/api/signup-precheck/complete', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ attemptId, userId: newUserId }),
      }).catch((err) => {
        if (typeof Sentry !== 'undefined') Sentry.captureException(err)
      })
    }

    const checkEmailParams = new URLSearchParams({ email })
    if (newUserId) checkEmailParams.set('uid', newUserId)
    if (redirectTo) checkEmailParams.set('redirectTo', redirectTo)
    router.push(`/check-email?${checkEmailParams.toString()}`)
    return true
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setError('')

    if (!businessName.trim() || !email.trim() || !password) {
      setError('All fields are required.')
      return
    }
    if (password.length < 12) {
      setError('Password must be at least 12 characters.')
      return
    }
    if (!captchaToken) {
      setError('Please complete the captcha.')
      return
    }

    setLoading(true)

    let precheckAttemptId: string | null = null
    let flagged = false
    try {
      const pre = await fetch('/api/signup-precheck', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email }),
      })
      if (pre.ok) {
        const preData = await pre.json()
        if (preData?.attemptId) precheckAttemptId = preData.attemptId
        if (preData?.flagged === true) flagged = true
      }
    } catch (err) {
      // Silent — must not block real signup
      if (typeof Sentry !== 'undefined') Sentry.captureException(err)
    }

    if (flagged && precheckAttemptId) {
      setLoading(false)
      setPendingAttemptId(precheckAttemptId)
      setShowWarningModal(true)
      return
    }

    const ok = await runSignup(precheckAttemptId, false)
    if (!ok) setLoading(false)
  }

  async function handleModalContinue() {
    setModalLoading(true)
    try {
      await fetch('/api/signup-precheck/dismiss', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ attemptId: pendingAttemptId, outcome: 'flag_dismissed' }),
      })
    } catch (err) {
      if (typeof Sentry !== 'undefined') Sentry.captureException(err)
    }
    setShowWarningModal(false)
    setModalLoading(false)
    setLoading(true)
    const ok = await runSignup(pendingAttemptId, true)
    if (!ok) setLoading(false)
  }

  async function handleModalCancel() {
    try {
      fetch('/api/signup-precheck/dismiss', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ attemptId: pendingAttemptId, outcome: 'flag_shown_abandoned' }),
      }).catch(() => {})
    } catch {
      // ignore
    }
    setShowWarningModal(false)
    setPendingAttemptId(null)
    resetCaptcha()
  }

  async function handleGoogleSignIn() {
    setError('')
    const supabase = createClient()
    const { error: oauthError } = await supabase.auth.signInWithOAuth({
      provider: 'google',
      options: {
        redirectTo: redirectTo
          ? `${window.location.origin}/auth/callback?redirectTo=${encodeURIComponent(redirectTo)}`
          : `${window.location.origin}/auth/callback`,
      },
    })
    if (oauthError) {
      setError(oauthError.message)
    }
  }

  return (
    <>
      {showWarningModal && (
        <SignupWarningModal
          onContinue={handleModalContinue}
          onCancel={handleModalCancel}
          loading={modalLoading}
        />
      )}
      <div className="w-full max-w-sm">
      <div className="rounded-xl border border-white/[0.12] bg-[#161616] px-8 py-10">
        {referredBy && (
          <p className="text-xs text-[#F5B84B] mb-4 text-center">
            You&apos;ve been referred — sign up to help someone earn a discount.
          </p>
        )}
        <h2 className="font-serif text-2xl font-semibold text-white mb-1">
          Create your account
        </h2>
        <p className="text-gray-400 text-sm mb-8">
          Free forever. No credit card required.
        </p>

        {/* Google SSO */}
        <button
          type="button"
          onClick={handleGoogleSignIn}
          className="w-full flex items-center justify-center gap-3 rounded-lg bg-white text-black font-medium text-sm px-4 py-3 hover:bg-gray-100 transition-colors mb-6"
        >
          <svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true">
            <path
              fill="#4285F4"
              d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"
            />
            <path
              fill="#34A853"
              d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"
            />
            <path
              fill="#FBBC05"
              d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l3.66-2.84z"
            />
            <path
              fill="#EA4335"
              d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"
            />
          </svg>
          Continue with Google
        </button>

        {/* Divider */}
        <div className="flex items-center gap-3 mb-6">
          <div className="flex-1 h-px bg-white/[0.12]" />
          <span className="text-gray-500 text-[10px] tracking-widest uppercase">
            or sign up with email
          </span>
          <div className="flex-1 h-px bg-white/[0.12]" />
        </div>

        {/* Fields */}
        <form onSubmit={handleSubmit} noValidate className="space-y-4">
          <div>
            <label
              htmlFor="business-name"
              className="block text-sm text-gray-400 mb-1.5"
            >
              Business name
            </label>
            <input
              id="business-name"
              type="text"
              autoComplete="organization"
              value={businessName}
              onChange={(e) => setBusinessName(e.target.value)}
              required
              className="w-full rounded-lg border border-white/20 bg-transparent px-4 py-3 text-white text-sm placeholder-gray-600 focus:outline-none focus:border-white/40 transition-colors"
              placeholder="Sunny Side Salon"
            />
          </div>

          <div>
            <label
              htmlFor="signup-email"
              className="block text-sm text-gray-400 mb-1.5"
            >
              Email
            </label>
            <input
              id="signup-email"
              type="email"
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              className="w-full rounded-lg border border-white/20 bg-transparent px-4 py-3 text-white text-sm placeholder-gray-600 focus:outline-none focus:border-white/40 transition-colors"
              placeholder="you@business.com"
            />
          </div>

          <div>
            <label
              htmlFor="signup-password"
              className="block text-sm text-gray-400 mb-1.5"
            >
              Password
            </label>
            <div className="relative">
              <input
                id="signup-password"
                type={showPassword ? 'text' : 'password'}
                autoComplete="new-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                minLength={12}
                className="w-full rounded-lg border border-white/20 bg-transparent px-4 py-3 pr-10 text-white text-sm placeholder-gray-600 focus:outline-none focus:border-white/40 transition-colors"
                placeholder="Min. 12 characters"
              />
              <button
                type="button"
                onClick={() => setShowPassword((v) => !v)}
                className="absolute inset-y-0 right-3 flex items-center text-gray-500 hover:text-gray-300 transition-colors"
                aria-label={showPassword ? 'Hide password' : 'Show password'}
              >
                {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
              </button>
            </div>
          </div>

          {/* Turnstile captcha */}
          <div className="flex justify-center pt-2">
            <Turnstile
              ref={turnstileRef}
              siteKey={siteKey}
              onSuccess={(token) => setCaptchaToken(token)}
              onError={() => {
                setCaptchaToken(null)
                setError('Captcha failed to load. Please refresh and try again.')
              }}
              onExpire={() => setCaptchaToken(null)}
              options={{ theme: 'dark', size: 'normal' }}
            />
          </div>

          {error && (
            <p role="alert" className="text-red-400 text-sm">
              {error}
            </p>
          )}
          {error === 'This email is already registered.' && (
            <p className="text-sm text-center">
              <Link
                href={redirectTo ? `/login?redirectTo=${encodeURIComponent(redirectTo)}` : '/login'}
                className="text-ominvo-gold underline hover:text-ominvo-gold/80 transition-colors"
              >
                Sign in instead
              </Link>
            </p>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-lg border border-white/30 bg-transparent text-white font-medium text-sm px-4 py-3 hover:bg-white/5 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? 'Creating account...' : 'Create my account →'}
          </button>
        </form>

        <p className="mt-6 text-center text-gray-600 text-xs">
          By signing up you agree to our{' '}
          <Link href="/terms" className="underline hover:text-gray-400 transition-colors">
            Terms
          </Link>{' '}
          and{' '}
          <Link href="/privacy" className="underline hover:text-gray-400 transition-colors">
            Privacy Policy
          </Link>
          .
        </p>
      </div>
    </div>
    </>
  )
}
