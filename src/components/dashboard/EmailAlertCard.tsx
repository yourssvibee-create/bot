'use client'

import { useState } from 'react'

export default function EmailAlertCard() {
  const [sending, setSending] = useState(false)
  const [sendResult, setSendResult] = useState<string | null>(null)

  async function sendTestAlert() {
    setSending(true)
    setSendResult(null)
    try {
      const res = await fetch('/api/send-review-alert', { method: 'POST' })
      const data = await res.json()
      if (!res.ok) throw new Error(data.error || 'Failed')
      setSendResult('Test alert sent — check your inbox.')
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed'
      setSendResult(`Failed: ${message}`)
    } finally {
      setSending(false)
    }
  }

  return (
    <div className="max-w-md mx-auto mt-12 bg-white/5 border border-white/10 rounded-2xl p-6">
      <h3 className="text-white font-semibold text-lg mb-2">Email alerts</h3>
      <p className="text-gray-400 text-sm mb-4">
        Send a test review alert to your inbox to verify everything works.
      </p>
      <button
        onClick={sendTestAlert}
        disabled={sending}
        className="bg-white text-black rounded-full px-5 py-2 text-sm font-medium disabled:opacity-60"
      >
        {sending ? 'Sending...' : 'Send test alert'}
      </button>
      {sendResult && (
        <p className={`mt-3 text-sm ${sendResult.startsWith('Failed') ? 'text-red-400' : 'text-emerald-400'}`}>
          {sendResult}
        </p>
      )}
    </div>
  )
}
