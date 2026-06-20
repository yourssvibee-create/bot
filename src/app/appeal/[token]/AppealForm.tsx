'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'

const MIN = 50
const MAX = 2000

export default function AppealForm({ token, businessName }: { token: string; businessName: string }) {
  const router = useRouter()
  const [message, setMessage] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const len = message.length
  const valid = len >= MIN && len <= MAX

  async function handleSubmit() {
    if (!valid || submitting) return
    setSubmitting(true)
    setError(null)
    try {
      const res = await fetch('/api/appeal/submit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ token, message }),
      })
      if (res.ok) {
        router.refresh()
      } else {
        const json = await res.json().catch(() => ({}))
        setError(json.error ?? 'Submission failed — please try again.')
        setSubmitting(false)
      }
    } catch {
      setError('Network error — please try again.')
      setSubmitting(false)
    }
  }

  return (
    <div>
      <p className="text-gray-400 text-sm mb-4">
        Explain why you believe the suspension was made in error. Be specific — appeals reviewed within 7 business days.
        This is your one opportunity: only one appeal per suspension is allowed.
      </p>

      <p className="text-xs text-gray-500 mb-1">
        Appeal for <span className="text-gray-300">{businessName}</span>
      </p>

      <textarea
        value={message}
        onChange={(e) => setMessage(e.target.value)}
        disabled={submitting}
        rows={8}
        maxLength={MAX}
        placeholder="Explain what happened and why this suspension should be reversed…"
        className="w-full bg-[#161616] border border-white/15 rounded-xl px-4 py-3 text-sm text-white resize-none focus:border-[#F5B84B]/60 focus:outline-none transition-colors placeholder:text-gray-600 disabled:opacity-50 mb-2"
      />

      <div className="flex items-center justify-between mb-4">
        <span className={`text-xs ${len < MIN ? 'text-gray-600' : len > MAX ? 'text-red-400' : 'text-gray-500'}`}>
          {len} / {MAX} characters {len < MIN && `(${MIN - len} more needed)`}
        </span>
      </div>

      {error && (
        <p className="text-red-400 text-sm mb-4">{error}</p>
      )}

      <button
        onClick={handleSubmit}
        disabled={!valid || submitting}
        className="w-full py-3 bg-white text-black text-sm font-semibold rounded-full hover:bg-gray-100 transition-colors disabled:opacity-40 disabled:cursor-not-allowed"
      >
        {submitting ? 'Submitting…' : 'Submit appeal'}
      </button>
    </div>
  )
}
