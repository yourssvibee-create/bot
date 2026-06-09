import type { Metadata } from 'next'
import Link from 'next/link'
import { Bell, Mail, Filter, Clock, Smartphone, Settings } from 'lucide-react'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import SunEffect from '@/components/home/SunEffect'

export const metadata: Metadata = {
  title: 'Instant Alerts — Ominvo',
  description: 'Get notified the moment a new Google review lands. Never miss a negative review again. Instant email alerts for small business owners.',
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
  { Icon: Bell,       title: 'Star rating front and center', body: 'See the rating at a glance before you open the full review.' },
  { Icon: Mail,       title: 'Reviewer name and excerpt',    body: "Enough context to know what you're walking into." },
  { Icon: Filter,     title: 'Filter by star rating',        body: "Only get alerted on 1-star reviews if that's all you care about." },
  { Icon: Clock,      title: 'Sent within seconds',          body: 'Not batched. Not delayed. The moment we receive it.' },
  { Icon: Smartphone, title: 'Works on any device',          body: 'Plain email — reads perfectly on phone, desktop, anywhere.' },
  { Icon: Settings,   title: 'Configurable in settings',     body: 'Change your preferences anytime from your account settings.' },
]

export default function InstantAlertsPage() {
  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      {/* HERO */}
      <section className="relative px-4 sm:px-6 md:px-12 pt-20 sm:pt-28 pb-16 sm:pb-20 overflow-hidden">
        <SunEffect />
        <div className="relative z-10 max-w-4xl mx-auto text-center">
          <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] font-medium mb-4">
            Instant Alerts
          </p>
          <h1
            className="font-serif text-4xl sm:text-5xl md:text-6xl leading-tight mb-6"
            style={GRADIENT_HEADING}
          >
            Know the moment a review lands.
          </h1>
          <p className="text-gray-400 text-base sm:text-lg max-w-2xl mx-auto mb-8 leading-relaxed">
            Most business owners find out about bad reviews days later — from a friend, a family member, or a lost customer. Ominvo emails you the second Google notifies us. No lag. No checking. No surprises.
          </p>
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
              Available on Chad and GigaChad · Free 14-day history on Noob
            </span>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* HOW IT WORKS */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">
              How it works
            </p>
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              From review to inbox in seconds.
            </h2>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            {[
              {
                num: '1',
                title: 'A customer leaves a review',
                body: 'Google notifies Ominvo via the Business Profile API.',
              },
              {
                num: '2',
                title: 'Ominvo processes it instantly',
                body: 'We parse the rating, reviewer name, and review text.',
              },
              {
                num: '3',
                title: 'You get the email',
                body: 'Subject line, star rating, review excerpt, and a one-click link to reply.',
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

      {/* FEATURE DETAILS */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-10">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">
              What you get
            </p>
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              Everything in the alert email.
            </h2>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
            {FEATURE_TILES.map(({ Icon, title, body }) => (
              <div key={title} className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
                <Icon size={24} className="text-[#F5B84B] mb-4" />
                <p className="text-white font-semibold text-sm mb-1.5">{title}</p>
                <p className="text-gray-500 text-sm leading-relaxed">{body}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* TIER CALLOUT */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-3xl mx-auto">
          <div className="bg-[#161616] border border-[#F5B84B]/25 rounded-2xl p-8 sm:p-10">
            <h2 className="font-serif text-2xl sm:text-3xl text-white mb-4">
              Included on Chad and GigaChad.
            </h2>
            <p className="text-gray-400 text-sm leading-relaxed mb-6">
              Noob gets basic review visibility but no alerts. Upgrade to Chad ($24/mo on annual) to unlock instant email notifications, granular filters, and digest preferences.
            </p>
            <Link
              href="/pricing"
              className="inline-flex items-center text-sm font-semibold text-[#F5B84B] hover:text-[#e5a93b] transition-colors"
            >
              See all plan features →
            </Link>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* FINAL CTA */}
      <section className="px-4 sm:px-6 md:px-12 py-20 sm:py-28">
        <div className="max-w-3xl mx-auto text-center">
          <h2
            className="font-serif text-3xl sm:text-4xl md:text-5xl mb-5"
            style={GRADIENT_HEADING}
          >
            Stop finding out too late.
          </h2>
          <p className="text-gray-400 text-base sm:text-lg mb-10">
            Join the waitlist. Be first in when we launch July 23.
          </p>
          <Link
            href="/waitlist"
            className="inline-block bg-[#F5B84B] text-black rounded-full px-7 py-3.5 text-sm font-bold hover:bg-[#e5a93b] transition-colors"
          >
            Join the waitlist
          </Link>
        </div>
      </section>

      <SiteFooter />
    </div>
  )
}
