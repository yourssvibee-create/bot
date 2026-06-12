import type { Metadata } from 'next'
import Link from 'next/link'
import { Bell, Filter, Zap, Clock, CalendarDays, Settings2 } from 'lucide-react'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import SunEffect from '@/components/home/SunEffect'

export const metadata: Metadata = {
  title: 'Alert Preferences — Ominvo',
  description: 'Tune your Google review alerts. Filter by rating, pick instant or digest, schedule for any time of day. Available on Chad and GigaChad.',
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
  { Icon: Bell,         title: 'Master on/off switch',         body: 'One toggle controls every email alert. Off means silence.' },
  { Icon: Filter,       title: 'All reviews or 1–3 star only', body: 'Stop the 5-star pings if your inbox is full. Bad reviews still come through.' },
  { Icon: Zap,          title: 'Instant mode',                 body: 'Email lands within seconds. The default for owners who can\'t afford to find out late.' },
  { Icon: Clock,        title: 'Daily digest',                 body: 'One email per day at the time you choose — 8am, 10am, all the way to 10pm.' },
  { Icon: CalendarDays, title: 'Weekly digest',                body: 'Once a week on the day you pick. Best for low-volume locations.' },
  { Icon: Settings2,    title: 'Change anytime',               body: 'Switch from instant to daily, swap the time, flip filters — no code, no support ticket.' },
]

export default function AlertPreferencesPage() {
  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      {/* HERO */}
      <section className="relative px-4 sm:px-6 md:px-12 pt-20 sm:pt-28 pb-16 sm:pb-20 overflow-hidden">
        <SunEffect />
        <div className="relative z-10 max-w-4xl mx-auto text-center">
          <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] font-medium mb-4">
            Alert Preferences
          </p>
          <h1
            className="font-serif text-4xl sm:text-5xl md:text-6xl leading-tight mb-6"
            style={GRADIENT_HEADING}
          >
            Your alerts. Your rules.
          </h1>
          <p className="text-gray-400 text-base sm:text-lg max-w-2xl mx-auto mb-8 leading-relaxed">
            Most review tools blast every notification at you the moment it lands. That works for a 1-star meltdown — not so much for the fifteenth glowing 5-star at 11pm on a Saturday. Ominvo lets you decide which reviews are worth interrupting your day, and when.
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
              Available on Chad and GigaChad · Configure anytime in Settings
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
              Set it once. Change it anytime.
            </h2>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            {[
              {
                num: '1',
                title: 'Turn alerts on',
                body: 'One master toggle in Settings. Off by default until you opt in.',
              },
              {
                num: '2',
                title: 'Pick what matters',
                body: 'All new reviews, or only 1–3 star reviews. Skip the noise from happy customers if you want.',
              },
              {
                num: '3',
                title: 'Pick your rhythm',
                body: 'Instant for urgent stuff. Daily or weekly digest if you\'d rather batch it. Pick the exact time of day you want the email.',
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
              What you control
            </p>
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              Every preference, explained.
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
              Noob gets basic review visibility but no email alerts — which means no alert preferences either. Upgrade to Chad ($24/mo on annual) to unlock the master toggle, star filter, and instant/daily/weekly delivery.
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
            Stop getting pinged for every 5-star.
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
