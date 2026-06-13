'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'

export default function AcceptInviteClient({
  token,
  userEmail,
}: {
  token: string
  userEmail: string
}) {
  const router = useRouter()
  const [status, setStatus] = useState<'idle' | 'loading' | 'success' | 'error'>('idle')
  const [error, setError] = useState<string | null>(null)

  async function handleAccept() {
    setStatus('loading')
    setError(null)
    try {
      const res = await fetch('/api/team/accept', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ token }),
      })
      const data = await res.json()
      if (!res.ok) {
        setError(data.error ?? 'Something went wrong. Please try again.')
        setStatus('error')
        return
      }
      setStatus('success')
      setTimeout(() => router.push('/dashboard'), 2000)
    } catch {
      setError('Network error. Please check your connection and try again.')
      setStatus('error')
    }
  }

  if (status === 'success') {
    return (
      <div className="bg-white/5 border border-white/10 rounded-2xl p-8 text-center">
        <p className="text-[#F5B84B] text-sm font-medium mb-2">You're in!</p>
        <p className="text-gray-400 text-sm">Taking you to your dashboard…</p>
      </div>
    )
  }

  return (
    <div className="bg-white/5 border border-white/10 rounded-2xl p-8">
      <p className="text-white font-serif text-xl font-semibold mb-2">Team invitation</p>
      <p className="text-gray-400 text-sm mb-1">Accepting as:</p>
      <p className="text-white text-sm font-medium mb-8">{userEmail}</p>

      {error && <p className="text-red-400 text-sm mb-4">{error}</p>}

      <button
        onClick={handleAccept}
        disabled={status === 'loading'}
        className="w-full inline-flex items-center justify-center bg-white text-black rounded-full px-5 py-2.5 text-sm font-medium hover:bg-gray-100 transition-colors disabled:opacity-60 disabled:cursor-not-allowed"
      >
        {status === 'loading' ? 'Accepting…' : 'Accept invitation'}
      </button>

      <p className="mt-5 text-center text-gray-500 text-xs">
        Wrong account?{' '}
        <Link
          href="/login"
          className="text-gray-400 hover:text-white transition-colors"
        >
          Sign in with a different account
        </Link>
      </p>
    </div>
  )
}
