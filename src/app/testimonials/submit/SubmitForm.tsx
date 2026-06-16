'use client'

import { useState } from 'react'

const BUSINESS_TYPES = [
  { value: 'salons', label: 'Salon' },
  { value: 'restaurants', label: 'Restaurant' },
  { value: 'gyms', label: 'Gym' },
  { value: 'dental', label: 'Dental office' },
  { value: 'med spas', label: 'Med spa' },
  { value: 'auto services', label: 'Auto services' },
  { value: 'home services', label: 'Home services' },
  { value: 'other', label: 'Other' },
] as const

export default function SubmitForm() {
  const [fullName, setFullName] = useState('')
  const [reviewText, setReviewText] = useState('')
  const [businessType, setBusinessType] = useState('')
  const [otherType, setOtherType] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [submitted, setSubmitted] = useState<'approved' | 'flagged' | null>(null)

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setError(null)
    setLoading(true)

    try {
      const res = await fetch('/api/testimonials/submit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          full_name: fullName,
          review_text: reviewText,
          business_type: businessType,
          other_business_type: businessType === 'other' ? otherType : undefined,
        }),
      })
      const data = await res.json()
      if (!res.ok) {
        setError(data.error ?? 'Something went wrong. Please try again.')
        return
      }
      setSubmitted(data.status)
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
        <h2 className="font-serif text-xl text-white mb-2">
          {submitted === 'approved' ? 'Thanks for sharing.' : "Thanks — we'll take a look."}
        </h2>
        <p className="text-gray-400 text-sm leading-relaxed">
          {submitted === 'approved'
            ? 'Your testimonial has been published.'
            : 'Your feedback is under review and will be published shortly.'}
        </p>
      </div>
    )
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      <div>
        <label htmlFor="full-name" className="block text-sm text-gray-400 mb-1.5">
          Full name
        </label>
        <input
          id="full-name"
          type="text"
          value={fullName}
          onChange={e => setFullName(e.target.value)}
          required
          placeholder="Jane Smith"
          className="w-full rounded-lg border border-white/20 bg-transparent px-4 py-3 text-white text-sm placeholder-gray-600 focus:outline-none focus:border-white/40 transition-colors"
        />
      </div>

      <div>
        <label htmlFor="review-text" className="block text-sm text-gray-400 mb-1.5">
          Your experience
        </label>
        <textarea
          id="review-text"
          value={reviewText}
          onChange={e => setReviewText(e.target.value)}
          required
          rows={4}
          placeholder="Tell us what you think of Ominvo..."
          className="w-full rounded-lg border border-white/20 bg-transparent px-4 py-3 text-white text-sm placeholder-gray-600 focus:outline-none focus:border-white/40 transition-colors resize-none"
        />
      </div>

      <div>
        <label htmlFor="business-type" className="block text-sm text-gray-400 mb-1.5">
          Business type
        </label>
        <select
          id="business-type"
          value={businessType}
          onChange={e => setBusinessType(e.target.value)}
          required
          className="w-full rounded-lg border border-white/20 bg-[#161616] px-4 py-3 text-white text-sm focus:outline-none focus:border-white/40 transition-colors"
        >
          <option value="" disabled>Select your business type</option>
          {BUSINESS_TYPES.map(bt => (
            <option key={bt.value} value={bt.value}>{bt.label}</option>
          ))}
        </select>
      </div>

      {businessType === 'other' && (
        <div>
          <label htmlFor="other-type" className="block text-sm text-gray-400 mb-1.5">
            Specify your business type
          </label>
          <input
            id="other-type"
            type="text"
            value={otherType}
            onChange={e => setOtherType(e.target.value.slice(0, 30))}
            required
            maxLength={30}
            placeholder="e.g. Yoga studio"
            className="w-full rounded-lg border border-white/20 bg-transparent px-4 py-3 text-white text-sm placeholder-gray-600 focus:outline-none focus:border-white/40 transition-colors"
          />
          <p className="text-xs text-gray-600 mt-1 text-right">{otherType.length}/30</p>
        </div>
      )}

      {error && (
        <p className="text-red-400 text-sm">{error}</p>
      )}

      <button
        type="submit"
        disabled={loading}
        className="w-full rounded-lg bg-[#F5B84B] text-black font-semibold text-sm px-4 py-3 hover:bg-[#e5a93b] transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {loading ? 'Submitting...' : 'Submit testimonial →'}
      </button>
    </form>
  )
}
