'use client'

import { useState, useRef } from 'react'
import Link from 'next/link'
import { Turnstile, TurnstileInstance } from '@marsidev/react-turnstile'
import { createClient } from '@/lib/supabase/client'

export default function ForgotPasswordForm() {
  const [email, setEmail] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [sent, setSent] = useState(false)
  const [captchaToken, setCaptchaToken] = useState<string | null>(null)
  const turnstileRef = useRef<TurnstileInstance | null>(null)

  const siteKey = process.env.NEXT_PUBLIC_TURNSTILE_SITE_KEY ?? ''

  function resetCaptcha() {
    turnstileRef.current?.reset()
    setCaptchaToken(null)
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setError('')

    if (!email.trim()) {
      setError('Email is required.')
      return
    }

    if (!captchaToken) {
      setError('Please complete the captcha.')
      return
    }

    setLoading(true)
    const supabase = createClient()
    const { error: authError } = await supabase.auth.resetPasswordForEmail(email, {
      redirectTo: `${window.location.origin}/reset-password`,
      captchaToken,
    } as Parameters<typeof supabase.auth.resetPasswordForEmail>[1])
    setLoading(false)

    if (authError) {
      setError(authError.message)
      resetCaptcha()
      return
    }

    setSent(true)
  }

  if (sent) {
    return (
      <div className="w-full max-w-sm">
        <div className="rounded-xl border border-white/[0.12] bg-white/[0.03] px-8 py-10">
          <h2 className="font-serif text-2xl font-semibold text-white mb-1">
            Check your email
          </h2>
          <p className="text-gray-400 text-sm mb-8">
            If an account exists for that email, we sent a reset link. The link expires in 1 hour.
          </p>
          <Link href="/login" className="text-white hover:underline text-sm">
            Back to sign in
          </Link>
        </div>
      </div>
    )
  }

  return (
    <div className="w-full max-w-sm">
      <div className="rounded-xl border border-white/[0.12] bg-white/[0.03] px-8 py-10">
        <h2 className="font-serif text-2xl font-semibold text-white mb-1">
          Reset your password
        </h2>
        <p className="text-gray-400 text-sm mb-8">
          Enter your email and we&apos;ll send you a reset link.
        </p>

        <form onSubmit={handleSubmit} noValidate className="space-y-4">
          <div>
            <label
              htmlFor="forgot-email"
              className="block text-sm text-gray-400 mb-1.5"
            >
              Email
            </label>
            <input
              id="forgot-email"
              type="email"
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              className="w-full rounded-lg border border-white/20 bg-transparent px-4 py-3 text-white text-sm placeholder-gray-600 focus:outline-none focus:border-white/40 transition-colors"
              placeholder="you@business.com"
            />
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

          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-lg border border-white/30 bg-transparent text-white font-medium text-sm px-4 py-3 hover:bg-white/5 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? 'Sending...' : 'Send reset link →'}
          </button>
        </form>

        <p className="mt-6 text-center text-gray-500 text-sm">
          Don&apos;t have an account?{' '}
          <Link href="/signup" className="text-white hover:underline">
            Create one
          </Link>
        </p>
      </div>
    </div>
  )
}
