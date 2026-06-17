'use client'

import { useState } from 'react'

export default function SupportForm() {
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [businessName, setBusinessName] = useState('')
  const [description, setDescription] = useState('')
  const [mediaLink, setMediaLink] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [submitted, setSubmitted] = useState(false)

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setError(null)
    setLoading(true)

    try {
      const res = await fetch('/api/support/submit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, email, businessName, description, mediaLink }),
      })
      const data = await res.json()
      if (!res.ok) {
        setError(data.error ?? 'Something went wrong. Please try again.')
        return
      }
      setSubmitted(true)
    } catch {
      setError('Network error. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  if (submitted) {
    return (
      <div className="bg-white/5 border border-white/10 rounded-2xl p-8 text-center">
        <p className="text-[#F5B84B] text-3xl mb-4">✓</p>
        <h2 className="font-serif text-xl text-white mb-2">Message sent.</h2>
        <p className="text-gray-400 text-sm leading-relaxed">
          We&apos;ve received your request and will reply to{' '}
          <span className="text-gray-300">{email}</span> within one business day.
        </p>
      </div>
    )
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      <div>
        <label htmlFor="support-name" className="block text-sm text-gray-400 mb-1.5">
          Your name
        </label>
        <input
          id="support-name"
          type="text"
          value={name}
          onChange={e => setName(e.target.value)}
          required
          placeholder="Jane Smith"
          className="w-full rounded-lg border border-white/20 bg-transparent px-4 py-3 text-white text-sm placeholder-gray-600 focus:outline-none focus:border-white/40 transition-colors"
        />
      </div>

      <div>
        <label htmlFor="support-email" className="block text-sm text-gray-400 mb-1.5">
          Email address
        </label>
        <input
          id="support-email"
          type="email"
          value={email}
          onChange={e => setEmail(e.target.value)}
          required
          placeholder="jane@example.com"
          className="w-full rounded-lg border border-white/20 bg-transparent px-4 py-3 text-white text-sm placeholder-gray-600 focus:outline-none focus:border-white/40 transition-colors"
        />
      </div>

      <div>
        <label htmlFor="support-business" className="block text-sm text-gray-400 mb-1.5">
          Business name
        </label>
        <input
          id="support-business"
          type="text"
          value={businessName}
          onChange={e => setBusinessName(e.target.value)}
          required
          placeholder="Jane's Salon"
          className="w-full rounded-lg border border-white/20 bg-transparent px-4 py-3 text-white text-sm placeholder-gray-600 focus:outline-none focus:border-white/40 transition-colors"
        />
      </div>

      <div>
        <label htmlFor="support-description" className="block text-sm text-gray-400 mb-1.5">
          How can we help?
        </label>
        <textarea
          id="support-description"
          value={description}
          onChange={e => setDescription(e.target.value)}
          required
          rows={5}
          placeholder="Describe your issue or question..."
          className="w-full rounded-lg border border-white/20 bg-transparent px-4 py-3 text-white text-sm placeholder-gray-600 focus:outline-none focus:border-white/40 transition-colors resize-none"
        />
      </div>

      <div>
        <label htmlFor="support-media" className="block text-sm text-gray-400 mb-1.5">
          Link to a screenshot or video (Google Drive, Loom, etc.) — optional
        </label>
        <input
          id="support-media"
          type="url"
          value={mediaLink}
          onChange={e => setMediaLink(e.target.value)}
          placeholder="https://drive.google.com/..."
          className="w-full rounded-lg border border-white/20 bg-transparent px-4 py-3 text-white text-sm placeholder-gray-600 focus:outline-none focus:border-white/40 transition-colors"
        />
      </div>

      {error && (
        <p className="text-red-400 text-sm">{error}</p>
      )}

      <button
        type="submit"
        disabled={loading}
        className="w-full rounded-lg bg-[#F5B84B] text-black font-semibold text-sm px-4 py-3 hover:bg-[#e5a93b] transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {loading ? 'Sending...' : 'Send message →'}
      </button>
    </form>
  )
}
