'use client'

import { useEffect, useState } from 'react'
import { useConsent } from './ConsentProvider'
import Toggle from './Toggle'

export default function CookiePreferencesModal() {
  const { consent, closePreferences, savePreferences } = useConsent()
  const [analytics, setAnalytics] = useState<boolean>(
    consent?.analytics ?? false,
  )

  // Lock body scroll while modal is open
  useEffect(() => {
    const previous = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    return () => {
      document.body.style.overflow = previous
    }
  }, [])

  // Close on Escape
  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (e.key === 'Escape') closePreferences()
    }
    window.addEventListener('keydown', handler)
    return () => window.removeEventListener('keydown', handler)
  }, [closePreferences])

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="cookie-modal-heading"
      className="fixed inset-0 z-[70] flex items-center justify-center px-4 py-6"
    >
      {/* Backdrop */}
      <button
        type="button"
        aria-label="Close preferences"
        onClick={closePreferences}
        className="absolute inset-0 bg-black/70 backdrop-blur-sm"
      />

      {/* Card */}
      <div className="relative z-10 w-full max-w-lg bg-[#0A0A0A] border border-white/[0.1] rounded-2xl shadow-2xl shadow-black/60 max-h-[90vh] overflow-y-auto">
        <div className="p-6 md:p-8">
          <h2
            id="cookie-modal-heading"
            className="text-lg font-semibold text-white mb-1"
          >
            Cookie preferences
          </h2>
          <p className="text-xs text-gray-400 mb-6 leading-relaxed">
            Choose what Ominvo can store on your device. Essential cookies are
            required for the site to work and cannot be turned off.
          </p>

          <div className="space-y-4 mb-6">
            {/* Essential */}
            <div className="border border-white/[0.08] rounded-xl p-4 bg-white/[0.02]">
              <div className="flex items-start justify-between gap-4 mb-1">
                <h3 className="text-sm font-semibold text-white">Essential</h3>
                <span className="shrink-0 text-[10px] font-bold uppercase tracking-wider text-[#F5B84B] bg-[#F5B84B]/10 border border-[#F5B84B]/30 px-2 py-1 rounded-full">
                  Always on
                </span>
              </div>
              <p className="text-xs text-gray-400 leading-relaxed">
                Sign-in session, Cloudflare Turnstile abuse check, Stripe
                checkout. Without these, the site cannot function.
              </p>
            </div>

            {/* Analytics */}
            <div className="border border-white/[0.08] rounded-xl p-4 bg-white/[0.02]">
              <div className="flex items-start justify-between gap-4 mb-1">
                <h3 className="text-sm font-semibold text-white">Analytics</h3>
                <Toggle
                  checked={analytics}
                  onChange={setAnalytics}
                  label="Toggle analytics cookies"
                />
              </div>
              <p className="text-xs text-gray-400 leading-relaxed">
                Anonymous usage data that helps us see which pages and features
                people actually use. Currently not active — Ominvo runs no
                analytics scripts today. This toggle stores your choice so it is
                honoured the moment we add them.
              </p>
            </div>
          </div>

          <div className="flex items-center justify-end gap-2">
            <button
              type="button"
              onClick={closePreferences}
              className="px-4 py-2 rounded-full text-xs font-medium text-gray-300 hover:text-white border border-white/[0.1] hover:border-white/30 transition-colors"
            >
              Cancel
            </button>
            <button
              type="button"
              onClick={() => savePreferences(analytics)}
              className="px-5 py-2 rounded-full text-xs font-semibold text-black bg-[#F5B84B] hover:bg-[#f5c468] transition-colors"
            >
              Save preferences
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
