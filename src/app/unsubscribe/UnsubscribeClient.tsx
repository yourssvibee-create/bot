'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'

const REASONS = [
  { value: 'too_many_emails', label: 'Too many emails' },
  { value: 'check_manually', label: 'I check reviews manually' },
  { value: 'not_relevant', label: "Alerts aren't relevant to me" },
  { value: 'other', label: 'Other' },
]

export default function UnsubscribeClient({
  uid,
  token,
}: {
  uid: string
  token: string
}) {
  const router = useRouter()
  const [selected, setSelected] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(false)

  async function handleConfirm() {
    if (!selected) return
    setLoading(true)
    setError(false)
    try {
      const res = await fetch('/api/unsubscribe', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ uid, token, reason: selected }),
      })
      if (!res.ok) throw new Error('failed')
      router.push('/unsubscribe?status=success')
    } catch {
      setLoading(false)
      setError(true)
    }
  }

  return (
    <div className="space-y-4">
      <p className="text-gray-400 text-sm">
        Before you go — help us improve by telling us why:
      </p>
      <div className="space-y-2">
        {REASONS.map((r) => (
          <button
            key={r.value}
            onClick={() => setSelected(r.value)}
            className={`w-full text-left rounded-xl px-4 py-3 text-sm border transition-all ${
              selected === r.value
                ? 'border-[#F5B84B]/60 bg-[#F5B84B]/10 text-white'
                : 'border-white/10 bg-white/5 text-gray-400 hover:border-white/20 hover:text-white'
            }`}
          >
            {r.label}
          </button>
        ))}
      </div>
      {error && (
        <p className="text-red-400 text-sm">Something went wrong. Please try again.</p>
      )}
      <button
        onClick={handleConfirm}
        disabled={!selected || loading}
        className="w-full rounded-full bg-white text-black py-2.5 text-sm font-medium hover:bg-gray-100 transition-colors disabled:opacity-40 disabled:cursor-not-allowed"
      >
        {loading ? 'Unsubscribing...' : 'Confirm unsubscribe'}
      </button>
    </div>
  )
}
