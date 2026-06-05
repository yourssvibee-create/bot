'use client'

import { useState, useRef, useEffect } from 'react'
import { CheckCircle2, Clock, Star } from 'lucide-react'
import SunEffect from '@/components/home/SunEffect'

type FormState = 'idle' | 'loading' | 'success_beta' | 'success_launch' | 'already_registered' | 'error'

const BUSINESS_TYPES = [
  { value: 'salon', label: 'Salon & Barber' },
  { value: 'restaurant', label: 'Restaurant & Cafe' },
  { value: 'gym', label: 'Gym & Studio' },
  { value: 'dentist', label: 'Dental Office' },
  { value: 'other', label: 'Other' },
]

const REFERRAL_SOURCES = [
  { value: 'instagram', label: 'Instagram' },
  { value: 'facebook', label: 'Facebook' },
  { value: 'tiktok', label: 'TikTok' },
  { value: 'youtube', label: 'YouTube' },
  { value: 'x', label: 'X (Twitter)' },
  { value: 'linkedin', label: 'LinkedIn' },
  { value: 'google', label: 'Google Search' },
  { value: 'friend', label: 'Friend or Colleague' },
  { value: 'other', label: 'Other' },
]

export default function WaitlistForm() {
  const [formState, setFormState] = useState<FormState>('idle')
  const [email, setEmail] = useState('')
  const [name, setName] = useState('')
  const [businessName, setBusinessName] = useState('')
  const [businessType, setBusinessType] = useState('')
  const [referralSource, setReferralSource] = useState('')
  const [showBusinessType, setShowBusinessType] = useState(false)
  const [showReferralSource, setShowReferralSource] = useState(false)
  const [businessTypeOther, setBusinessTypeOther] = useState('')
  const [referralSourceOther, setReferralSourceOther] = useState('')

  const businessTypeRef = useRef<HTMLDivElement>(null)
  const referralSourceRef = useRef<HTMLDivElement>(null)

  const getDropdownStyle = (ref: React.RefObject<HTMLDivElement | null>) => {
    if (!ref.current) return {}
    const rect = ref.current.getBoundingClientRect()
    return {
      position: 'fixed' as const,
      top: rect.bottom + 4,
      left: rect.left,
      width: rect.width,
      zIndex: 9999,
    }
  }

  const getDropdownStyleUp = (ref: React.RefObject<HTMLDivElement | null>) => {
    if (!ref.current) return {}
    const rect = ref.current.getBoundingClientRect()
    return {
      position: 'fixed' as const,
      bottom: window.innerHeight - rect.top + 4,
      left: rect.left,
      width: rect.width,
      zIndex: 9999,
    }
  }

  useEffect(() => {
    const handleScroll = () => {
      setShowBusinessType(false)
      setShowReferralSource(false)
    }
    window.addEventListener('scroll', handleScroll, true)
    return () => window.removeEventListener('scroll', handleScroll, true)
  }, [])

  const handleSubmit = async () => {
    if (!email.trim()) return
    setFormState('loading')
    try {
      const res = await fetch('/api/waitlist', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email,
          name,
          business_name: businessName,
          business_type: businessType,
          referral_source: referralSource,
          business_type_other: businessTypeOther.trim() || undefined,
          referral_source_other: referralSourceOther.trim() || undefined,
        }),
      })
      const data = await res.json()
      if (data.status === 'already_registered') {
        setFormState('already_registered')
      } else if (data.status === 'success' && data.cohort === 'beta') {
        setFormState('success_beta')
      } else if (data.status === 'success' && data.cohort === 'launch') {
        setFormState('success_launch')
      } else {
        setFormState('error')
      }
    } catch {
      setFormState('error')
    }
  }

  const inputClass =
    'w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-white placeholder-gray-500 text-sm focus:outline-none focus:border-[#F5B84B]/50 transition-colors'

  return (
    <div className="min-h-screen bg-[#0A0A0A] flex items-center justify-center relative overflow-hidden px-4 py-20">
      {(showBusinessType || showReferralSource) && (
        <div
          className="fixed inset-0 z-40"
          onClick={() => { setShowBusinessType(false); setShowReferralSource(false) }}
        />
      )}
      <SunEffect />

      <div className="relative max-w-md w-full bg-[#161616] border border-white/[0.12] rounded-2xl p-8">
        <img src="/brand/ominvo-logo-horizontal.svg" alt="Ominvo" className="h-7 mb-6" />

        {/* SUCCESS: BETA */}
        {formState === 'success_beta' && (
          <div className="flex flex-col items-center gap-4 py-4 text-center">
            <CheckCircle2 size={48} className="text-[#F5B84B]" />
            <h1 className="text-2xl font-serif" style={{ background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent' }}>You&apos;re in the beta.</h1>
            <p className="text-sm text-gray-400">
              We&apos;ll reach out before July 23rd with everything you need to get started. Keep
              building something great.
            </p>
            <p className="text-xs text-gray-500">Check your inbox for a confirmation email.</p>
          </div>
        )}

        {/* SUCCESS: LAUNCH LIST */}
        {formState === 'success_launch' && (
          <div className="flex flex-col items-center gap-4 py-4 text-center">
            <Clock size={48} className="text-[#F5B84B]" />
            <h1 className="text-2xl font-serif" style={{ background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent' }}>You&apos;re on the launch list.</h1>
            <p className="text-sm text-gray-400">
              The 20 beta spots filled up, but you&apos;re first in line when we open to everyone.
              We&apos;ll email you before public launch with early access and beta pricing.
            </p>
            <p className="text-xs text-gray-500">Follow along as we build:</p>
            <div className="flex items-center gap-2">
              {/* X (Twitter) */}
              <a
                href="#"
                className="w-9 h-9 rounded-full border border-white/20 flex items-center justify-center text-gray-400 hover:text-white hover:border-white/40 transition-colors"
                aria-label="X (Twitter)"
              >
                <svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-4.714-6.231-5.401 6.231H2.742l7.736-8.852L1.254 2.25H8.08l4.259 5.631 5.905-5.631Zm-1.161 17.52h1.833L7.084 4.126H5.117z" />
                </svg>
              </a>
              {/* LinkedIn */}
              <a
                href="#"
                className="w-9 h-9 rounded-full border border-white/20 flex items-center justify-center text-gray-400 hover:text-white hover:border-white/40 transition-colors"
                aria-label="LinkedIn"
              >
                <svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 0 1-2.063-2.065 2.064 2.064 0 1 1 2.063 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z" />
                </svg>
              </a>
              {/* Instagram */}
              <a
                href="#"
                className="w-9 h-9 rounded-full border border-white/20 flex items-center justify-center text-gray-400 hover:text-white hover:border-white/40 transition-colors"
                aria-label="Instagram"
              >
                <svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zm0-2.163c-3.259 0-3.667.014-4.947.072-4.358.2-6.78 2.618-6.98 6.98-.059 1.281-.073 1.689-.073 4.948 0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98 1.281.058 1.689.072 4.948.072 3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98-1.281-.059-1.69-.073-4.949-.073zm0 5.838a6.162 6.162 0 1 0 0 12.324 6.162 6.162 0 0 0 0-12.324zM12 16a4 4 0 1 1 0-8 4 4 0 0 1 0 8zm6.406-11.845a1.44 1.44 0 1 0 0 2.881 1.44 1.44 0 0 0 0-2.881z" />
                </svg>
              </a>
              {/* YouTube */}
              <a
                href="#"
                className="w-9 h-9 rounded-full border border-white/20 flex items-center justify-center text-gray-400 hover:text-white hover:border-white/40 transition-colors"
                aria-label="YouTube"
              >
                <svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z" />
                </svg>
              </a>
            </div>
          </div>
        )}

        {/* ALREADY REGISTERED */}
        {formState === 'already_registered' && (
          <div className="flex flex-col items-center gap-4 py-4 text-center">
            <Star size={48} className="text-[#F5B84B]" />
            <h1 className="text-2xl font-serif" style={{ background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent' }}>You&apos;re already on the list.</h1>
            <p className="text-sm text-gray-400">
              We already have your details. We&apos;ll be in touch before launch.
            </p>
          </div>
        )}

        {/* FORM (idle / loading / error) */}
        {(formState === 'idle' || formState === 'loading' || formState === 'error') && (
          <>
            <div className="mb-6">
              <span className="inline-block text-xs font-medium text-[#F5B84B] bg-[#F5B84B]/10 rounded-full px-3 py-1 mb-3">
                Private Beta
              </span>
              <h1 className="text-2xl font-serif mb-2" style={{ background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent' }}>
                Get early access to Ominvo
              </h1>
              <p className="text-sm text-gray-400">
                20 spots for the private beta. Be among the first owners to try it before public
                launch.
              </p>
            </div>

            <div className="flex flex-col gap-4">
              {/* Email */}
              <div>
                <label className="block text-xs text-gray-400 mb-1.5">Email address</label>
                <input
                  type="email"
                  placeholder="your@email.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  disabled={formState === 'loading'}
                  className={inputClass}
                />
              </div>

              {/* Name */}
              <div>
                <label className="block text-xs text-gray-400 mb-1.5">
                  Your name <span className="text-gray-600">optional</span>
                </label>
                <input
                  type="text"
                  placeholder="Maria"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  disabled={formState === 'loading'}
                  className={inputClass}
                />
              </div>

              {/* Business name */}
              <div>
                <label className="block text-xs text-gray-400 mb-1.5">
                  Business name <span className="text-gray-600">optional</span>
                </label>
                <input
                  type="text"
                  placeholder="Glow Studio"
                  value={businessName}
                  onChange={(e) => setBusinessName(e.target.value)}
                  disabled={formState === 'loading'}
                  className={inputClass}
                />
              </div>

              {/* Business type */}
              <div>
                <label className="block text-xs text-gray-400 mb-1.5">
                  Business type <span className="text-gray-600">optional</span>
                </label>
                <div className="relative" ref={businessTypeRef}>
                  <button
                    type="button"
                    onClick={() => setShowBusinessType(!showBusinessType)}
                    disabled={formState === 'loading'}
                    className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-sm text-left flex items-center justify-between focus:outline-none focus:border-[#F5B84B]/50 transition-colors disabled:opacity-60"
                  >
                    <span className={businessType ? 'text-white' : 'text-gray-500'}>
                      {businessType
                        ? BUSINESS_TYPES.find(t => t.value === businessType)?.label
                        : 'What type of business?'}
                    </span>
                    <svg
                      width="12" height="12" viewBox="0 0 12 12" fill="none"
                      className={`text-gray-400 transition-transform ${showBusinessType ? 'rotate-180' : ''}`}
                    >
                      <path d="M2 4L6 8L10 4" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
                    </svg>
                  </button>
                  {showBusinessType && (
                    <div style={getDropdownStyle(businessTypeRef)} className="bg-[#1a1a1a] border border-white/10 rounded-xl overflow-hidden shadow-xl">
                      {BUSINESS_TYPES.map((option) => (
                        <button
                          key={option.value}
                          type="button"
                          onClick={() => { setBusinessType(option.value); setShowBusinessType(false) }}
                          className="w-full px-4 py-3 text-sm text-left text-gray-300 hover:bg-white/5 hover:text-white transition-colors"
                        >
                          {option.label}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
                {businessType === 'other' && (
                  <input
                    type="text"
                    placeholder="Please describe your business type"
                    value={businessTypeOther}
                    onChange={(e) => setBusinessTypeOther(e.target.value.slice(0, 100))}
                    disabled={formState === 'loading'}
                    maxLength={100}
                    className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-white placeholder-gray-500 text-sm focus:outline-none focus:border-[#F5B84B]/50 transition-colors mt-2"
                  />
                )}
              </div>

              {/* Referral source */}
              <div>
                <label className="block text-xs text-gray-400 mb-1.5">
                  Where did you hear about us? <span className="text-gray-600">optional</span>
                </label>
                <div className="relative" ref={referralSourceRef}>
                  <button
                    type="button"
                    onClick={() => setShowReferralSource(!showReferralSource)}
                    disabled={formState === 'loading'}
                    className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-sm text-left flex items-center justify-between focus:outline-none focus:border-[#F5B84B]/50 transition-colors disabled:opacity-60"
                  >
                    <span className={referralSource ? 'text-white' : 'text-gray-500'}>
                      {referralSource
                        ? REFERRAL_SOURCES.find(s => s.value === referralSource)?.label
                        : 'How did you find us?'}
                    </span>
                    <svg
                      width="12" height="12" viewBox="0 0 12 12" fill="none"
                      className={`text-gray-400 transition-transform ${showReferralSource ? 'rotate-180' : ''}`}
                    >
                      <path d="M2 4L6 8L10 4" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
                    </svg>
                  </button>
                  {showReferralSource && (
                    <div style={getDropdownStyleUp(referralSourceRef)} className="bg-[#1a1a1a] border border-white/10 rounded-xl overflow-hidden shadow-xl">
                      {REFERRAL_SOURCES.map((option) => (
                        <button
                          key={option.value}
                          type="button"
                          onClick={() => { setReferralSource(option.value); setShowReferralSource(false) }}
                          className="w-full px-4 py-3 text-sm text-left text-gray-300 hover:bg-white/5 hover:text-white transition-colors"
                        >
                          {option.label}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
                {referralSource === 'other' && (
                  <input
                    type="text"
                    placeholder="Tell us how you found us"
                    value={referralSourceOther}
                    onChange={(e) => setReferralSourceOther(e.target.value.slice(0, 100))}
                    disabled={formState === 'loading'}
                    maxLength={100}
                    className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-white placeholder-gray-500 text-sm focus:outline-none focus:border-[#F5B84B]/50 transition-colors mt-2"
                  />
                )}
              </div>

              {/* Submit */}
              <button
                onClick={handleSubmit}
                disabled={formState === 'loading'}
                className="w-full bg-white text-black rounded-full py-3 font-semibold text-sm hover:bg-gray-100 transition-colors disabled:opacity-60 disabled:cursor-not-allowed"
              >
                {formState === 'loading' ? 'Joining...' : 'Claim Your Spot'}
              </button>

              {formState === 'error' && (
                <p className="text-sm text-red-400 text-center">
                  Something went wrong. Please try again.
                </p>
              )}
            </div>
          </>
        )}
      </div>
    </div>
  )
}
