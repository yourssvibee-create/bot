import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import Link from 'next/link'
import PricingClient from './PricingClient'

// FLIP TO false ON JULY 23 LAUNCH DAY
const PRE_LAUNCH = true

type Tier = 'noob' | 'chad' | 'gigachad'

function getCTAHref(tier: Tier): string {
  if (PRE_LAUNCH) return '/waitlist'
  // Post-launch routing (logged-out → signup with tier preselect; logged-in handled later)
  if (tier === 'noob') return '/signup?plan=noob'
  return `/signup?plan=${tier}`
}

function getCTALabel(tier: Tier): string {
  if (PRE_LAUNCH) {
    if (tier === 'noob') return 'Join the waitlist'
    if (tier === 'chad') return 'Join waitlist — Chad'
    return 'Join waitlist — GigaChad'
  }
  if (tier === 'noob') return 'Start free'
  if (tier === 'chad') return 'Get Chad'
  return 'Get GigaChad'
}

export const metadata = {
  title: 'Pricing — Ominvo',
  description: "Simple, honest pricing for AI-powered Google review management. Start free, upgrade when you're ready. Cancel anytime.",
}

export default function PricingPage() {
  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      {/* HERO */}
      <section className="px-4 sm:px-6 md:px-12 pt-20 sm:pt-28 pb-12 sm:pb-16">
        <div className="max-w-5xl mx-auto text-center">
          <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-4">
            Pricing
          </p>
          <h1 className="font-serif text-4xl sm:text-5xl md:text-6xl text-white leading-tight mb-5">
            One review can change everything.
          </h1>
          <p className="text-gray-400 text-base sm:text-lg max-w-xl mx-auto mb-6">
            Simple pricing. No surprises. Cancel anytime.
          </p>
          <div className="inline-flex items-center gap-2 bg-[#F5B84B]/10 border border-[#F5B84B]/25 rounded-full px-4 py-1.5">
            <span className="text-[#F5B84B] text-xs font-medium">
              Save up to 33% with annual billing — coming soon
            </span>
          </div>
        </div>
      </section>

      {/* GOLD DIVIDER */}
      <div className="max-w-5xl mx-auto px-4 sm:px-6 md:px-12">
        <div className="w-full h-px bg-gradient-to-r from-transparent via-[#F5B84B]/40 to-transparent" />
      </div>

      {/* PLAN CARDS */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-6xl mx-auto">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-5 md:gap-6 items-stretch">
            {/* NOOB */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-3xl p-7 sm:p-8 flex flex-col">
              <div className="mb-5">
                <p className="text-white font-semibold text-xl mb-1.5">Noob</p>
                <p className="text-gray-500 text-sm leading-relaxed">
                  For solo owners testing the waters.
                </p>
              </div>

              <div className="mb-6">
                <span className="font-serif text-5xl text-white">$0</span>
                <span className="text-gray-500 text-sm ml-1.5">/month</span>
                <p className="text-gray-600 text-xs mt-1.5">Forever free</p>
              </div>

              <div className="border-t border-white/10 mb-6" />

              <ul className="space-y-3 mb-8 flex-1">
                {[
                  '10 reviews per month',
                  '5 AI replies per month',
                  'Google reviews only',
                  'Basic dashboard',
                  'Email support',
                ].map(f => (
                  <li key={f} className="flex items-start gap-3">
                    <span className="text-gray-600 text-sm mt-0.5">✓</span>
                    <span className="text-gray-400 text-sm leading-relaxed">{f}</span>
                  </li>
                ))}
              </ul>

              <Link
                href={getCTAHref('noob')}
                className="block w-full text-center border border-white/20 text-white rounded-full py-3 text-sm font-medium hover:bg-white/5 transition-colors"
              >
                {getCTALabel('noob')}
              </Link>
            </div>

            {/* CHAD — highlighted */}
            <div className="bg-[#1a1508] border-2 border-[#F5B84B]/45 rounded-3xl p-7 sm:p-8 relative md:scale-[1.03] md:shadow-[0_0_40px_-12px_rgba(245,184,75,0.25)] flex flex-col">
              <span className="absolute -top-3 left-1/2 -translate-x-1/2 bg-[#F5B84B] text-black text-xs font-bold px-3 py-1 rounded-full whitespace-nowrap">
                Most Popular
              </span>

              <div className="mb-5">
                <p className="text-white font-semibold text-xl mb-1.5">Chad</p>
                <p className="text-[#F5B84B]/80 text-sm leading-relaxed">
                  For the single-location pro.
                </p>
              </div>

              <div className="mb-6">
                <span className="font-serif text-5xl text-[#F5B84B]">$30</span>
                <span className="text-gray-500 text-sm ml-1.5">/month</span>
                <p className="text-gray-500 text-xs mt-1.5">Billed monthly. Cancel anytime.</p>
              </div>

              <div className="border-t border-[#F5B84B]/20 mb-6" />

              <ul className="space-y-3 mb-8 flex-1">
                {[
                  'Unlimited reviews',
                  'Unlimited AI replies',
                  'Google reviews (beta)',
                  'Email alerts — instant',
                  'Granular alert preferences',
                  'Full analytics dashboard',
                  'AI replies in your voice',
                ].map(f => (
                  <li key={f} className="flex items-start gap-3">
                    <span className="text-[#F5B84B] text-sm mt-0.5">✓</span>
                    <span className="text-gray-200 text-sm leading-relaxed">{f}</span>
                  </li>
                ))}
              </ul>

              <Link
                href={getCTAHref('chad')}
                className="block w-full text-center bg-[#F5B84B] text-black rounded-full py-3 text-sm font-bold hover:bg-[#e5a93b] transition-colors"
              >
                {getCTALabel('chad')}
              </Link>
            </div>

            {/* GIGACHAD */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-3xl p-7 sm:p-8 relative flex flex-col">
              <span className="absolute -top-3 right-6 bg-[#F5B84B]/10 border border-[#F5B84B]/30 text-[#F5B84B] text-xs font-semibold px-3 py-1 rounded-full">
                Best for Teams
              </span>

              <div className="mb-5">
                <p className="text-white font-semibold text-xl mb-1.5">GigaChad</p>
                <p className="text-gray-500 text-sm leading-relaxed">
                  For multi-staff teams scaling reputation.
                </p>
              </div>

              <div className="mb-6">
                <span className="font-serif text-5xl text-white">$99</span>
                <span className="text-gray-500 text-sm ml-1.5">/month</span>
                <p className="text-gray-600 text-xs mt-1.5">Billed monthly. Cancel anytime.</p>
              </div>

              <div className="border-t border-white/10 mb-6" />

              <ul className="space-y-3 mb-8 flex-1">
                {[
                  'Everything in Chad',
                  'Review generation (QR + SMS)',
                  'One-tap mobile approval',
                  'Competitor tracking',
                  'Team accounts (3 seats)',
                  'Monthly report card email',
                  'AI tone learning',
                ].map(f => (
                  <li key={f} className="flex items-start gap-3">
                    <span className="text-[#F5B84B]/70 text-sm mt-0.5">✓</span>
                    <span className="text-gray-300 text-sm leading-relaxed">{f}</span>
                  </li>
                ))}
              </ul>

              <Link
                href={getCTAHref('gigachad')}
                className="block w-full text-center border border-[#F5B84B]/40 text-[#F5B84B] rounded-full py-3 text-sm font-semibold hover:bg-[#F5B84B]/10 transition-colors"
              >
                {getCTALabel('gigachad')}
              </Link>
            </div>
          </div>

          <p className="mt-12 text-center text-gray-600 text-xs px-4">
            All plans include 14-day review history. No setup fees. Cancel any time.
            <span className="text-gray-700 mx-2">·</span>
            Stripe-secured payments.
          </p>
        </div>
      </section>

      <PricingClient />

      <SiteFooter />
    </div>
  )
}
