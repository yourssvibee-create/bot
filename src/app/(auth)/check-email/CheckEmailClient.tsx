'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import { Mail } from 'lucide-react'

type ResendState = 'idle' | 'loading' | 'sent' | 'error'

export default function CheckEmailClient({ email }: { email: string }) {
  const [state, setState] = useState<ResendState>('idle')
  const [errorMsg, setErrorMsg] = useState('')
  const [cooldown, setCooldown] = useState(0)

  useEffect(() => {
    if (cooldown <= 0) return
    const id = setTimeout(() => setCooldown((c) => c - 1), 1000)
    return () => clearTimeout(id)
  }, [cooldown])

  async function handleResend() {
    setState('loading')
    setErrorMsg('')
    try {
      const res = await fetch('/api/auth/resend-verification', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email }),
      })
      if (res.ok) {
        setState('sent')
        setCooldown(60)
      } else {
        const data = await res.json().catch(() => ({}))
        setState('error')
        setErrorMsg(data.error ?? 'Something went wrong. Please try again.')
      }
    } catch {
      setState('error')
      setErrorMsg('Network error. Please check your connection and try again.')
    }
  }

  function buttonLabel() {
    if (state === 'loading') return 'Resending...'
    if (state === 'sent' && cooldown > 0) return `Sent — resend in ${cooldown}s`
    if (state === 'error') return 'Try again'
    return 'Resend verification email'
  }

  const isDisabled = state === 'loading' || cooldown > 0

  return (
    <div className="w-full max-w-sm">
      <div className="rounded-xl border border-white/[0.12] bg-[#161616] px-8 py-10">
        {/* Mail icon */}
        <div className="flex justify-center mb-6">
          <div className="w-14 h-14 rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/20 flex items-center justify-center">
            <Mail size={24} color="#F5B84B" />
          </div>
        </div>

        <h2 className="font-serif text-2xl font-semibold text-white text-center mb-4">
          Check your email
        </h2>

        <p className="text-gray-400 text-sm text-center mb-1">
          We sent a verification link to
        </p>
        <p className="text-white font-medium text-sm text-center break-all mb-4">
          {email}
        </p>

        <p className="text-gray-500 text-xs text-center mb-8">
          Click the link in that email to verify your account and finish signing
          in. The link expires in 24 hours.
        </p>

        <button
          type="button"
          onClick={handleResend}
          disabled={isDisabled}
          className="w-full rounded-lg border border-white/30 bg-transparent text-white font-medium text-sm px-4 py-3 hover:bg-white/5 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {buttonLabel()}
        </button>

        {state === 'sent' && (
          <p className="mt-3 text-green-400 text-xs text-center">
            ✓ New link sent. Please check your inbox.
          </p>
        )}

        {state === 'error' && (
          <p role="alert" className="mt-3 text-red-400 text-xs text-center">
            {errorMsg}
          </p>
        )}

        {/* Divider */}
        <div className="my-6 h-px bg-white/[0.12]" />

        <p className="text-gray-500 text-xs text-center mb-2">
          Wrong email address?
        </p>
        <p className="text-center">
          <Link
            href="/signup"
            className="text-white text-sm hover:underline"
          >
            ← Sign up again
          </Link>
        </p>
      </div>

      <p className="mt-6 text-gray-600 text-xs text-center">
        Didn&apos;t get the email? Check your spam folder or try resending.
        Still stuck?{' '}
        <Link href="/help" className="underline hover:text-gray-400 transition-colors">
          Help Center
        </Link>
      </p>
    </div>
  )
}
