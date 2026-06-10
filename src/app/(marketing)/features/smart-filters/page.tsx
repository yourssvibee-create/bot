import type { Metadata } from 'next'
import Link from 'next/link'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import SunEffect from '@/components/home/SunEffect'

export const metadata: Metadata = {
  title: 'Smart Filters – Ominvo',
  description: 'Stop scrolling through every review. Smart Filters surface urgent 1-star problems and 5-star wins in seconds — not minutes.',
}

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

const FEATURE_TILES = [
  {
    title: 'Star rating filter',
    body: 'Triage by sentiment. Negative reviews first, testimonials last. One click to see only the reviews that actually need your attention.',
  },
  {
    title: 'Keyword spotting',
    body: 'Auto-flag mentions of "refund", "manager", "wait", or any term you choose. Spot the pattern before it becomes a reputation problem.',
  },
  {
    title: 'Status filters',
    body: 'Unanswered, AI-drafted, replied, escalated. Know exactly where each review stands — no mental tracking required.',
  },
  {
    title: 'Time windows',
    body: 'Last 24 hours, this week, since your last login. Catch up fast after a long weekend without wading through old noise.',
  },
  {
    title: 'Saved views',
    body: "Pin your top 3 filters. One click and you're focused. Same views, every time you open Ominvo — desktop or mobile.",
  },
  {
    title: 'Mobile-ready',
    body: 'Smart Filters work the same on your phone. Triage between coffees, reply from the car park, close the loop before the next customer walks in.',
  },
]

export default function SmartFiltersPage() {
  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      {/* SECTION 1 — HERO */}
      <section className="relative px-4 sm:px-6 md:px-12 pt-20 sm:pt-28 pb-16 sm:pb-20 overflow-hidden">
        <SunEffect />
        <div className="relative z-10 max-w-4xl mx-auto text-center">
          <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] font-medium mb-4">
            Smart Filters
          </p>
          <h1
            className="font-serif text-4xl sm:text-5xl md:text-6xl leading-tight mb-6"
            style={GRADIENT_HEADING}
          >
            See the reviews that matter. Skip the rest.
          </h1>
          <p className="text-gray-400 text-base sm:text-lg max-w-2xl mx-auto mb-8 leading-relaxed">
            Your review inbox grows every week. Smart Filters cut through the noise so you can fix the 1-star problems and surface the 5-star wins in seconds — not minutes.
          </p>

          {/* Star filter mock — static visual, no JS */}
          <div className="flex flex-col items-center gap-3 mb-8">
            <div className="inline-flex items-center bg-[#161616] border border-white/[0.12] rounded-full p-1 flex-wrap justify-center gap-0.5">
              <span className="text-gray-400 px-5 py-1.5 text-sm rounded-full">
                All
              </span>
              <span className="bg-[#F5B84B] text-black font-semibold rounded-full px-5 py-1.5 text-sm">
                ★ 1-2
              </span>
              <span className="text-gray-400 px-5 py-1.5 text-sm rounded-full">
                ★ 3
              </span>
              <span className="text-gray-400 px-5 py-1.5 text-sm rounded-full">
                ★ 4
              </span>
              <span className="text-gray-400 px-5 py-1.5 text-sm rounded-full">
                ★ 5
              </span>
            </div>
            <p className="text-xs text-gray-500">Showing 4 reviews · 1-2 stars · last 30 days</p>
          </div>

          {/* Dual CTAs */}
          <div className="flex flex-col sm:flex-row gap-3 justify-center mb-6">
            <Link
              href="/waitlist"
              className="inline-block bg-[#F5B84B] text-black rounded-full px-7 py-3.5 text-sm font-bold hover:bg-[#e5a93b] transition-colors"
            >
              Join the waitlist
            </Link>
            <Link
              href="/pricing"
              className="inline-block border border-white/20 text-white rounded-full px-7 py-3.5 text-sm font-medium hover:bg-white/5 transition-colors"
            >
              See pricing
            </Link>
          </div>
          <div className="inline-flex items-center bg-white/[0.04] border border-white/[0.08] rounded-full px-4 py-1.5">
            <span className="text-xs text-gray-400">
              Smart Filters on GigaChad · All reviews visible on Chad and Noob
            </span>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 2 — HOW IT WORKS */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">How it works</p>
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              Three steps to a cleaner inbox.
            </h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {[
              {
                num: '1',
                title: 'Choose your filter',
                body: 'Star rating, keyword, status, or time window. Set it once and your view snaps to exactly what you need.',
              },
              {
                num: '2',
                title: 'Save your view',
                body: 'Pin "Urgent · 1-2★ · unanswered" to the top of your dashboard. It\'s there every time you log in — no re-clicking.',
              },
              {
                num: '3',
                title: 'Stay focused',
                body: "See only what needs you, every time you open Ominvo. Stop scrolling past five-star reviews to find the fire.",
              },
            ].map(step => (
              <div key={step.num} className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
                <div className="w-10 h-10 rounded-full bg-[#F5B84B]/15 border border-[#F5B84B]/30 flex items-center justify-center mb-4">
                  <span className="text-[#F5B84B] font-serif text-lg">{step.num}</span>
                </div>
                <p className="text-white font-semibold text-base mb-2">{step.title}</p>
                <p className="text-gray-500 text-sm leading-relaxed">{step.body}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 3 — FEATURE GRID */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">Features</p>
            <h2 className="font-serif text-3xl sm:text-4xl mb-3" style={GRADIENT_HEADING}>
              Every filter you actually need.
            </h2>
            <p className="text-gray-500 text-sm max-w-xl mx-auto">
              Smart Filters pair with the{' '}
              <Link
                href="/features/analytics-dashboard"
                className="text-[#F5B84B]/80 hover:text-[#F5B84B] transition-colors underline underline-offset-2"
              >
                Analytics Dashboard
              </Link>{' '}
              so the same data powering your charts is the data you triage from.
            </p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            {FEATURE_TILES.map(tile => (
              <div key={tile.title} className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
                <div className="w-8 h-8 rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/20 flex items-center justify-center mb-4">
                  <span className="text-[#F5B84B] text-sm">✦</span>
                </div>
                <p className="text-white font-semibold text-sm mb-2">{tile.title}</p>
                <p className="text-gray-500 text-sm leading-relaxed">{tile.body}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 4 — TIER CALLOUT */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-3xl mx-auto">
          <div className="bg-[#161616] border border-[#F5B84B]/30 rounded-2xl p-8 sm:p-10 text-center">
            <span className="inline-flex items-center bg-[#F5B84B]/10 border border-[#F5B84B]/20 rounded-full px-3 py-1 text-xs font-semibold text-[#F5B84B] mb-6">
              GigaChad only
            </span>
            <h2 className="font-serif text-2xl sm:text-3xl mb-4" style={GRADIENT_HEADING}>
              Smart Filters are part of GigaChad.
            </h2>
            <p className="text-gray-400 text-sm sm:text-base leading-relaxed mb-3 max-w-xl mx-auto">
              Available on GigaChad ($99/mo or $79/mo annual). Chad and Noob tiers can see all reviews —
              Smart Filters add the triage layer that single-location operators need at scale.
            </p>
            <p className="text-gray-500 text-sm leading-relaxed mb-8 max-w-xl mx-auto">
              High-volume verticals like{' '}
              <Link
                href="/industries/restaurants"
                className="text-[#F5B84B]/80 hover:text-[#F5B84B] transition-colors underline underline-offset-2"
              >
                restaurants
              </Link>{' '}
              getting 50+ reviews a month see the biggest lift — filters turn a 90-minute inbox review into a 10-minute triage.
            </p>
            <Link
              href="/pricing"
              className="inline-block text-sm font-semibold text-[#F5B84B] hover:text-white transition-colors"
            >
              See plans →
            </Link>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 5 — FINAL CTA */}
      <section className="px-4 sm:px-6 md:px-12 py-20 sm:py-28">
        <div className="max-w-3xl mx-auto text-center">
          <h2
            className="font-serif text-3xl sm:text-4xl md:text-5xl mb-5"
            style={GRADIENT_HEADING}
          >
            Stop scrolling. Start fixing.
          </h2>
          <p className="text-gray-400 text-base sm:text-lg mb-10">
            Smart Filters turn 100 weekly reviews into 5 that need you today. Pairs with{' '}
            <Link
              href="/features/ai-replies"
              className="text-[#F5B84B]/80 hover:text-[#F5B84B] transition-colors underline underline-offset-2"
            >
              AI Replies
            </Link>{' '}
            to close those 5 in minutes.
          </p>
          <Link
            href="/waitlist"
            className="inline-block bg-[#F5B84B] text-black rounded-full px-9 py-4 text-sm font-bold hover:bg-[#e5a93b] transition-colors mb-5"
          >
            Join the waitlist
          </Link>
          <div>
            <Link
              href="/pricing"
              className="text-sm text-gray-500 hover:text-gray-300 transition-colors"
            >
              See full pricing →
            </Link>
          </div>
        </div>
      </section>

      <SiteFooter />
    </div>
  )
}
