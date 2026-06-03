'use client'

import { useState, useEffect } from 'react'
import { useSearchParams } from 'next/navigation'
import Link from 'next/link'
import { Eye, EyeOff } from 'lucide-react'
import { createClient } from '@/lib/supabase/client'

export default function ResetPasswordForm() {
  const searchParams = useSearchParams()
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [success, setSuccess] = useState(false)
  const [exchanging, setExchanging] = useState(true)
  const [exchangeFailed, setExchangeFailed] = useState(false)

  useEffect(() => {
    const tokenHash = searchParams.get('token_hash')
    const type = searchParams.get('type')
    if (!tokenHash || type !== 'recovery') {
      setExchanging(false)
      setExchangeFailed(true)
      return
    }

    const supabase = createClient()
    supabase.auth.verifyOtp({ type: 'recovery', token_hash: tokenHash }).then(({ error: verifyError }) => {
      if (verifyError) {
        setExchanging(false)
        setExchangeFailed(true)
      } else {
        setExchanging(false)
      }
    })
  }, [searchParams])

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setError('')

    if (password.length < 12) {
      setError('Password must be at least 12 characters.')
      return
    }

    if (password !== confirmPassword) {
      setError("Passwords don't match.")
      return
    }

    setLoading(true)
    const supabase = createClient()
    const { error: updateError } = await supabase.auth.updateUser({ password })

    if (updateError) {
      setLoading(false)
      setError(updateError.message)
      return
    }

    await supabase.auth.signOut()
    setLoading(false)
    setSuccess(true)
  }

  if (exchanging) {
    return (
      <div className="w-full max-w-sm">
        <div className="rounded-xl border border-white/[0.12] bg-white/[0.03] px-8 py-10 flex items-center justify-center">
          <p className="text-gray-400 text-sm">Verifying your reset link...</p>
        </div>
      </div>
    )
  }

  if (exchangeFailed) {
    return (
      <div className="w-full max-w-sm">
        <div className="rounded-xl border border-white/[0.12] bg-white/[0.03] px-8 py-10">
          <h2 className="font-serif text-2xl font-semibold text-white mb-1">
            Link expired
          </h2>
          <p className="text-gray-400 text-sm mb-8">
            This reset link is invalid or has expired.
          </p>
          <Link
            href="/forgot-password"
            className="inline-block w-full text-center rounded-lg border border-white/30 bg-transparent text-white font-medium text-sm px-4 py-3 hover:bg-white/5 transition-colors"
          >
            Request a new link
          </Link>
        </div>
      </div>
    )
  }

  if (success) {
    return (
      <div className="w-full max-w-sm">
        <div className="rounded-xl border border-white/[0.12] bg-white/[0.03] px-8 py-10">
          <h2 className="font-serif text-2xl font-semibold text-white mb-1">
            Password updated
          </h2>
          <p className="text-gray-400 text-sm mb-8">
            Password updated. You can now sign in.
          </p>
          <Link href="/login" className="text-white hover:underline text-sm">
            Sign in
          </Link>
        </div>
      </div>
    )
  }

  return (
    <div className="w-full max-w-sm">
      <div className="rounded-xl border border-white/[0.12] bg-white/[0.03] px-8 py-10">
        <h2 className="font-serif text-2xl font-semibold text-white mb-1">
          Set new password
        </h2>
        <p className="text-gray-400 text-sm mb-8">
          Choose a strong password. Minimum 12 characters.
        </p>

        <form onSubmit={handleSubmit} noValidate className="space-y-4">
          <div>
            <label
              htmlFor="reset-password"
              className="block text-sm text-gray-400 mb-1.5"
            >
              New password
            </label>
            <div className="relative">
              <input
                id="reset-password"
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

          <div>
            <label
              htmlFor="reset-confirm-password"
              className="block text-sm text-gray-400 mb-1.5"
            >
              Confirm new password
            </label>
            <div className="relative">
              <input
                id="reset-confirm-password"
                type={showPassword ? 'text' : 'password'}
                autoComplete="new-password"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                required
                className="w-full rounded-lg border border-white/20 bg-transparent px-4 py-3 pr-10 text-white text-sm placeholder-gray-600 focus:outline-none focus:border-white/40 transition-colors"
                placeholder="Repeat your password"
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
            {loading ? 'Updating...' : 'Update password →'}
          </button>
        </form>
      </div>
    </div>
  )
}
