'use client'

import Link from 'next/link'
import { useConsent } from './ConsentProvider'

export default function CookieBanner() {
  const { acceptAll, rejectAll, openPreferences } = useConsent()

  return (
    <div
      role="dialog"
      aria-labelledby="cookie-banner-heading"
      aria-describedby="cookie-banner-description"
      className="fixed bottom-0 left-0 right-0 z-[60] px-4 pb-4 md:px-6 md:pb-6 pointer-events-none"
    >
      <div className="pointer-events-auto max-w-4xl mx-auto bg-[#0A0A0A] border border-white/[0.1] rounded-2xl shadow-2xl shadow-black/40 p-5 md:p-6">
        <div className="flex flex-col md:flex-row md:items-center gap-4 md:gap-6">
          <div className="flex-1">
            <h2
              id="cookie-banner-heading"
              className="text-sm font-semibold text-white mb-1"
            >
              Cookies on Ominvo
            </h2>
            <p
              id="cookie-banner-description"
              className="text-xs text-gray-400 leading-relaxed"
            >
              We use essential cookies to keep you signed in and protect against abuse.
              We may add optional analytics later — your choice will be remembered.{' '}
              <Link
                href="/privacy"
                className="text-gray-300 underline underline-offset-2 hover:text-white transition-colors"
              >
                Read our Privacy Policy
              </Link>
              .
            </p>
          </div>
          <div className="flex flex-col sm:flex-row gap-2 sm:flex-wrap md:flex-nowrap shrink-0">
            <button
              type="button"
              onClick={openPreferences}
              className="px-4 py-2 rounded-full text-xs font-medium text-gray-300 hover:text-white border border-white/[0.1] hover:border-white/30 transition-colors"
            >
              Manage preferences
            </button>
            <button
              type="button"
              onClick={rejectAll}
              className="px-4 py-2 rounded-full text-xs font-medium text-gray-300 hover:text-white border border-white/[0.1] hover:border-white/30 transition-colors"
            >
              Reject all
            </button>
            <button
              type="button"
              onClick={acceptAll}
              className="px-5 py-2 rounded-full text-xs font-semibold text-black bg-[#F5B84B] hover:bg-[#f5c468] transition-colors"
            >
              Accept all
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
