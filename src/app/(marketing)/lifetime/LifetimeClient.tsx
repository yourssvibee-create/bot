'use client'

import { useState } from 'react'
import Link from 'next/link'
import { X } from 'lucide-react'

const GRADIENT_HEADING = {
  background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)',
  WebkitBackgroundClip: 'text' as const,
  backgroundClip: 'text' as const,
  color: 'transparent' as const,
}

const GOLD_DIVIDER = (
  <div className="max-w-5xl mx-auto px-4 sm:px-6 md:px-12">
    <div className="w-full h-px bg-gradient-to-r from-transparent via-[#F5B84B]/40 to-transparent" />
  </div>
)

const PRICE_BLOCK = (
  <div className="text-center mb-8">
    <p
      className="font-serif text-5xl sm:text-6xl leading-none mb-2"
      style={GRADIENT_HEADING}
    >
      $79
    </p>
    <p className="text-gray-500 text-xs uppercase tracking-[0.15em]">
      One-time · Yours forever · 50 AI replies/month
    </p>
  </div>
)

export default function LifetimeClient({ preLaunch }: { preLaunch: boolean }) {
  const [loading, setLoading] = useState(false)
  const [billingError, setBillingError] = useState<string | null>(null)

  async function handleBuy() {
    setLoading(true)
    setBillingError(null)
    try {
      const res = await fetch('/api/create-checkout-session', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ tier: 'lifetime' }),
      })
      const data = await res.json()
      if (data.url) {
        window.location.href = data.url
      } else {
        setBillingError(data.error || 'Something went wrong. Try again.')
      }
    } catch {
      setBillingError('Something went wrong. Try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      {/* HERO */}
      <section className="px-4 sm:px-6 md:px-12 pt-20 sm:pt-28 pb-12 sm:pb-16">
        <div className="max-w-3xl mx-auto text-center">
          <div className="inline-flex items-center gap-2 bg-[#F5B84B]/10 border border-[#F5B84B]/25 rounded-full px-4 py-1.5 mb-6">
            <span className="text-[#F5B84B] text-xs font-medium">
              Limited time · Lifetime access
            </span>
          </div>
          <h1
            className="font-serif text-4xl sm:text-5xl md:text-6xl leading-tight mb-5"
            style={GRADIENT_HEADING}
          >
            Ominvo Lifetime Deal — AI Review Management With No Monthly Fees
          </h1>
          <p className="text-gray-400 text-base sm:text-lg max-w-xl mx-auto mb-8">
            One payment. AI-drafted replies to every Google review your business gets. No subscription, no surprises.
          </p>
          {PRICE_BLOCK}
          <div className="flex flex-col items-center gap-3">
            {preLaunch ? (
              <Link
                href="/signup"
                className="inline-block bg-[#F5B84B] text-black rounded-full px-8 py-3.5 text-sm font-bold hover:bg-[#e5a93b] transition-colors"
              >
                Sign up · Lock in $79
              </Link>
            ) : (
              <button
                onClick={handleBuy}
                disabled={loading}
                className={`inline-block bg-[#F5B84B] text-black rounded-full px-8 py-3.5 text-sm font-bold transition-colors ${loading ? 'opacity-70 cursor-not-allowed' : 'hover:bg-[#e5a93b]'}`}
              >
                {loading ? 'Redirecting…' : 'Get lifetime access — $79'}
              </button>
            )}
            <p className="text-gray-600 text-xs">
              One-time payment · No subscription · Secured by Stripe
            </p>
            {billingError && (
              <p className="text-red-400 text-xs">{billingError}</p>
            )}
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* WHAT YOU GET */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-3xl mx-auto">
          <div className="text-center mb-10">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">Included</p>
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              Everything in the deal
            </h2>
          </div>
          <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-7 sm:p-8">
            <ul className="space-y-4">
              {[
                'AI-drafted replies to your Google reviews (you review and post — one click)',
                'Email alerts when a new review arrives',
                'Review monitoring dashboard',
                '50 AI reply drafts per month',
                '1 Google Business Profile location',
              ].map(f => (
                <li key={f} className="flex items-start gap-3">
                  <span className="text-[#F5B84B] text-sm mt-0.5 flex-shrink-0">✓</span>
                  <span className="text-gray-300 text-sm leading-relaxed">{f}</span>
                </li>
              ))}
              <li className="flex items-start gap-3">
                <span className="text-[#F5B84B] text-sm mt-0.5 flex-shrink-0">✓</span>
                <span className="text-gray-300 text-sm leading-relaxed">
                  All features available at purchase date —{' '}
                  <Link
                    href="/changelog"
                    className="text-[#F5B84B]/80 hover:text-[#F5B84B] underline underline-offset-2"
                  >
                    see what&apos;s live today
                  </Link>
                </span>
              </li>
            </ul>
            <div className="mt-6 pt-5 border-t border-white/10">
              <Link
                href="/features"
                className="text-[#F5B84B]/70 hover:text-[#F5B84B] text-sm transition-colors"
              >
                See all features →
              </Link>
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* WHY CAPPED */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-3xl mx-auto">
          <div className="text-center mb-10">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">Transparency</p>
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              Why 50 replies a month?
            </h2>
          </div>
          <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-7 sm:p-8">
            <p className="text-gray-300 text-base leading-relaxed">
              50 replies a month is more than any single-location business needs — the average is 8 to 12. The cap exists because a lifetime deal means I&apos;m committing to serve you for years, possibly decades. Uncapped, a handful of power users could make that math not work. Capped at 50, it works forever. If you&apos;re hitting that ceiling every month,{' '}
              <Link
                href="/pricing"
                className="text-[#F5B84B]/80 hover:text-[#F5B84B] underline underline-offset-2"
              >
                Chad at $30/mo
              </Link>
              {' '}is the better fit.
            </p>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* WHAT'S NOT INCLUDED */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-3xl mx-auto">
          <div className="text-center mb-10">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">Exclusions</p>
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              What&apos;s not in this deal
            </h2>
          </div>
          <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-7 sm:p-8">
            <ul className="space-y-4">
              {[
                'SMS review generation (coming post-launch — not included in this deal)',
                'Competitor tracking (requires Google API approval in progress — not included)',
                'Team seats (single owner only)',
                'Features built after your purchase date',
              ].map(item => (
                <li key={item} className="flex items-start gap-3">
                  <X size={16} className="text-gray-600 flex-shrink-0 mt-0.5" />
                  <span className="text-gray-400 text-sm leading-relaxed">{item}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* FAQ */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-3xl mx-auto">
          <div className="text-center mb-10">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">Questions</p>
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              Questions
            </h2>
          </div>
          <div className="space-y-4">
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6 sm:p-7">
              <p className="text-white font-semibold text-base mb-3">What if Ominvo shuts down?</p>
              <p className="text-gray-400 text-sm leading-relaxed">
                Your access runs for as long as Ominvo operates. If the product is ever discontinued, I&apos;ll give at least 90 days notice so you&apos;re never caught off guard. This is a one-time purchase with no refunds — what you&apos;re buying is access for the life of the product.
              </p>
            </div>
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6 sm:p-7">
              <p className="text-white font-semibold text-base mb-3">Can I upgrade to Chad later?</p>
              <p className="text-gray-400 text-sm leading-relaxed">
                Yes — from your Settings page at any time. Your lifetime access ends when you upgrade; you&apos;ll be on a standard subscription from that point. No partial credits.
              </p>
            </div>
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6 sm:p-7">
              <p className="text-white font-semibold text-base mb-3">What&apos;s not included?</p>
              <p className="text-gray-400 text-sm leading-relaxed">
                See the list above — SMS, competitor tracking, team seats, and future features. Everything available today is yours.
              </p>
            </div>
          </div>
          <div className="mt-8 text-center">
            <Link
              href="/faq"
              className="text-[#F5B84B]/70 hover:text-[#F5B84B] text-sm transition-colors"
            >
              More questions? See the full FAQ →
            </Link>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* FINAL CTA */}
      <section className="px-4 sm:px-6 md:px-12 py-20 sm:py-28">
        <div className="max-w-3xl mx-auto text-center">
          <h2 className="font-serif text-3xl sm:text-4xl md:text-5xl mb-8" style={GRADIENT_HEADING}>
            Ready to stop paying monthly?
          </h2>
          {PRICE_BLOCK}
          <div className="flex flex-col items-center gap-3 mb-6">
            {preLaunch ? (
              <Link
                href="/signup"
                className="inline-block bg-[#F5B84B] text-black rounded-full px-8 py-3.5 text-sm font-bold hover:bg-[#e5a93b] transition-colors"
              >
                Sign up · Lock in $79
              </Link>
            ) : (
              <button
                onClick={handleBuy}
                disabled={loading}
                className={`inline-block bg-[#F5B84B] text-black rounded-full px-8 py-3.5 text-sm font-bold transition-colors ${loading ? 'opacity-70 cursor-not-allowed' : 'hover:bg-[#e5a93b]'}`}
              >
                {loading ? 'Redirecting…' : 'Get lifetime access — $79'}
              </button>
            )}
            <p className="text-gray-600 text-xs">
              One-time payment · No subscription · Secured by Stripe
            </p>
            {billingError && (
              <p className="text-red-400 text-xs">{billingError}</p>
            )}
          </div>
          <p className="text-gray-500 text-sm">
            Questions? Email{' '}
            <a
              href="mailto:support@ominvo.com"
              className="text-[#F5B84B]/80 hover:text-[#F5B84B] underline underline-offset-2"
            >
              support@ominvo.com
            </a>
          </p>
        </div>
      </section>
    </>
  )
}
