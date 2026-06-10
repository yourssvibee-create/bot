import type { Metadata } from 'next'
import Link from 'next/link'
import { DollarSign, Target, Zap } from 'lucide-react'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import SunEffect from '@/components/home/SunEffect'

export const metadata: Metadata = {
  title: 'Why Ominvo — Built for Single-Location Small Business',
  description:
    'Birdeye starts at $299/month. Podium starts at $399/month. Ominvo starts free. Here is why single-location small businesses are overpaying for tools built for enterprise.',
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

type CellVal = boolean | string

interface TableRow {
  feature: string
  birdeye: CellVal
  podium: CellVal
  ominvo: CellVal
}

const TABLE_ROWS: TableRow[] = [
  { feature: 'Google review monitoring',   birdeye: true,               podium: true,                ominvo: true },
  { feature: 'Instant review alerts',      birdeye: true,               podium: true,                ominvo: true },
  { feature: 'AI reply drafting',          birdeye: true,               podium: '— (add-on $99/mo)', ominvo: true },
  { feature: 'AI replies in base price',   birdeye: true,               podium: false,               ominvo: true },
  { feature: 'Response rate tracking',     birdeye: true,               podium: 'Limited',           ominvo: true },
  { feature: 'Rating trend chart',         birdeye: true,               podium: false,               ominvo: true },
  { feature: 'Star distribution',          birdeye: true,               podium: false,               ominvo: true },
  { feature: 'Review velocity',            birdeye: true,               podium: false,               ominvo: true },
  { feature: 'Competitor tracking',        birdeye: 'Growth ($349/mo)', podium: false,               ominvo: 'GigaChad ($79/mo)' },
  { feature: 'Free tier',                  birdeye: false,              podium: false,               ominvo: true },
  { feature: 'No annual contract',         birdeye: false,              podium: false,               ominvo: true },
  { feature: 'Setup fee',                  birdeye: '$500–$1,500',      podium: '$200–$500',         ominvo: 'None' },
  { feature: 'Year-one cost (1 location)', birdeye: '$4,500–$5,100',    podium: '$5,200–$6,500',     ominvo: '$288' },
]

function TableCell({ val, isOminvo }: { val: CellVal; isOminvo?: boolean }) {
  if (val === true) {
    return <span className="text-[#F5B84B] font-bold text-base">✓</span>
  }
  if (val === false) {
    return <span className="text-gray-600">—</span>
  }
  return (
    <span className={isOminvo ? 'text-white text-sm' : 'text-gray-400 text-sm'}>{val}</span>
  )
}

export default function WhyUsPage() {
  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      {/* SECTION 1 — HERO */}
      <section className="relative px-4 sm:px-6 md:px-12 pt-20 sm:pt-28 pb-16 sm:pb-20 overflow-hidden">
        <SunEffect />
        <div className="relative z-10 max-w-4xl mx-auto text-center">
          <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] font-medium mb-4">
            Why Ominvo
          </p>
          <h1
            className="font-serif text-4xl sm:text-5xl md:text-6xl leading-tight mb-6"
            style={GRADIENT_HEADING}
          >
            Built for your business. Not for a franchise.
          </h1>
          <p className="text-gray-400 text-base sm:text-lg max-w-2xl mx-auto mb-8 leading-relaxed">
            Birdeye and Podium are good products — for regional chains managing 10 locations with a full marketing team. If you run one salon, one gym, one dental office, or one restaurant, you are paying enterprise prices for features you will never open.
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
              Free to start · No annual contract · No setup fee
            </span>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 2 — PRICE REALITY */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="font-serif text-3xl sm:text-4xl mb-4" style={GRADIENT_HEADING}>
              What you actually pay in year one.
            </h2>
            <p className="text-gray-400 text-base max-w-2xl mx-auto">
              Not the monthly headline. The real first-year cost for a single location.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            {/* Birdeye card */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-8 flex flex-col">
              <p className="text-white font-semibold text-lg mb-3">Birdeye</p>
              <p className="font-serif text-4xl text-white mb-1">$4,500–$5,100</p>
              <p className="text-gray-500 text-sm mb-6">per location, year one</p>
              <ul className="space-y-1.5 flex-1">
                {[
                  '$299/mo base (annual contract)',
                  '$500–$1,500 setup fee',
                  '8% Innovation Fee at renewal',
                  'Requires Growth plan ($349) for competitor tracking',
                ].map(item => (
                  <li key={item} className="text-xs text-gray-500 flex gap-2">
                    <span className="text-gray-600 flex-shrink-0">·</span>
                    {item}
                  </li>
                ))}
              </ul>
              <div className="mt-6">
                <span className="inline-flex items-center bg-amber-500/10 border border-amber-500/20 text-amber-400 text-xs font-semibold px-3 py-1 rounded-full">
                  Annual contract required
                </span>
              </div>
            </div>

            {/* Podium card */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-8 flex flex-col">
              <p className="text-white font-semibold text-lg mb-3">Podium</p>
              <p className="font-serif text-4xl text-white mb-1">$5,200–$6,500</p>
              <p className="text-gray-500 text-sm mb-6">per location, year one</p>
              <ul className="space-y-1.5 flex-1">
                {[
                  '$399/mo base (annual contract)',
                  '$99/mo extra for AI replies',
                  '$200–$500 setup fee',
                  '10DLC carrier registration fees',
                  'D- BBB rating (contract disputes)',
                ].map(item => (
                  <li key={item} className="text-xs text-gray-500 flex gap-2">
                    <span className="text-gray-600 flex-shrink-0">·</span>
                    {item}
                  </li>
                ))}
              </ul>
              <div className="mt-6">
                <span className="inline-flex items-center bg-amber-500/10 border border-amber-500/20 text-amber-400 text-xs font-semibold px-3 py-1 rounded-full">
                  Annual contract required
                </span>
              </div>
            </div>

            {/* Ominvo card */}
            <div className="bg-[#161616] border border-[#F5B84B]/30 rounded-2xl p-8 flex flex-col">
              <p className="text-[#F5B84B] font-semibold text-lg mb-3">Ominvo</p>
              <p className="font-serif text-4xl text-[#F5B84B] mb-1">$288</p>
              <p className="text-gray-500 text-sm mb-6">per year on Chad annual</p>
              <ul className="space-y-1.5 flex-1">
                {[
                  '$24/mo on annual billing',
                  'No setup fee',
                  'No annual contract — cancel anytime',
                  'AI replies included',
                  'Free tier available (no credit card)',
                ].map(item => (
                  <li key={item} className="text-xs text-gray-500 flex gap-2">
                    <span className="text-gray-600 flex-shrink-0">·</span>
                    {item}
                  </li>
                ))}
              </ul>
              <div className="mt-6">
                <span className="inline-flex items-center bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs font-semibold px-3 py-1 rounded-full">
                  Or start free
                </span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 3 — COMPARISON TABLE */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="font-serif text-3xl sm:text-4xl mb-4" style={GRADIENT_HEADING}>
              Feature for feature.
            </h2>
            <p className="text-gray-400 text-base max-w-2xl mx-auto">
              Every feature that matters for Google review management.
            </p>
          </div>

          <div className="bg-[#111111] border border-white/[0.08] rounded-2xl overflow-hidden max-w-4xl mx-auto">
            {/* Header row */}
            <div className="bg-[#1a1a1a] px-6 py-4 grid grid-cols-4 gap-4">
              <div className="text-sm text-gray-400 font-semibold">Feature</div>
              <div className="text-sm text-gray-400 font-semibold text-center">Birdeye Starter</div>
              <div className="text-sm text-gray-400 font-semibold text-center">Podium Core</div>
              <div className="text-sm text-[#F5B84B] font-semibold text-center">Ominvo Chad</div>
            </div>

            {/* Data rows */}
            {TABLE_ROWS.map((row, i) => (
              <div
                key={row.feature}
                className={`grid grid-cols-4 gap-4 px-6 py-3.5 border-b border-white/[0.06] last:border-b-0 ${
                  i % 2 === 0 ? 'bg-[#111111]' : 'bg-[#131313]'
                }`}
              >
                <div className="text-sm text-gray-300">{row.feature}</div>
                <div className="text-center">
                  <TableCell val={row.birdeye} />
                </div>
                <div className="text-center">
                  <TableCell val={row.podium} />
                </div>
                <div className="text-center">
                  <TableCell val={row.ominvo} isOminvo />
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 4 — BAR CHART */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              Year-one cost. One location.
            </h2>
          </div>

          <div className="max-w-2xl mx-auto bg-[#161616] border border-white/[0.12] rounded-2xl p-8 space-y-6">
            <div className="flex items-center gap-4">
              <span className="w-40 text-sm text-gray-400 flex-shrink-0">Birdeye yr 1</span>
              <div className="flex-1 h-4 bg-white/10 rounded-full overflow-hidden">
                <div className="h-full rounded-full bg-[#6366f1]" style={{ width: '74%' }} />
              </div>
              <span className="text-sm font-semibold text-white w-16 text-right">$4,800</span>
            </div>

            <div className="flex items-center gap-4">
              <span className="w-40 text-sm text-gray-400 flex-shrink-0">Podium yr 1</span>
              <div className="flex-1 h-4 bg-white/10 rounded-full overflow-hidden">
                <div className="h-full rounded-full bg-[#8b5cf6]" style={{ width: '92%' }} />
              </div>
              <span className="text-sm font-semibold text-white w-16 text-right">$5,976</span>
            </div>

            <div className="flex items-center gap-4">
              <span className="w-40 text-sm text-gray-400 flex-shrink-0">Ominvo Chad yr 1</span>
              <div className="flex-1 h-4 bg-white/10 rounded-full overflow-hidden">
                <div className="h-full rounded-full bg-[#F5B84B]" style={{ width: '4%' }} />
              </div>
              <span className="text-sm font-semibold text-[#F5B84B] w-16 text-right">$288</span>
            </div>

            <div className="flex items-center gap-4">
              <span className="w-40 text-sm text-gray-400 flex-shrink-0">Ominvo Free yr 1</span>
              <div className="flex-1 h-4 bg-white/10 rounded-full overflow-hidden">
                <div
                  className="h-full rounded-full bg-[#10b981] min-w-[4px]"
                  style={{ width: '0.5%' }}
                />
              </div>
              <span className="text-sm font-semibold text-emerald-400 w-16 text-right">$0</span>
            </div>

            <p className="text-xs text-gray-500 italic pt-2">
              Year-one costs include setup fees and required add-ons for comparable feature set.
            </p>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 5 — THREE REASONS */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              Three reasons single-location businesses choose Ominvo.
            </h2>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-5">
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
              <DollarSign size={24} className="text-[#F5B84B] mb-4" />
              <p className="text-white font-semibold text-sm mb-1.5">
                10x cheaper for the same core features
              </p>
              <p className="text-gray-500 text-sm leading-relaxed">
                Birdeye and Podium charge enterprise prices because they sell to enterprises. Ominvo is priced for a business with one location, one owner, and one Google Business Profile.
              </p>
            </div>

            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
              <Target size={24} className="text-[#F5B84B] mb-4" />
              <p className="text-white font-semibold text-sm mb-1.5">
                No features you'll never use
              </p>
              <p className="text-gray-500 text-sm leading-relaxed">
                No SMS inbox. No webchat. No payments. No social media scheduler. No listings manager. Just Google review management — alerts, AI replies, and analytics.
              </p>
            </div>

            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
              <Zap size={24} className="text-[#F5B84B] mb-4" />
              <p className="text-white font-semibold text-sm mb-1.5">
                Works in 5 minutes, not 5 days
              </p>
              <p className="text-gray-500 text-sm leading-relaxed">
                Birdeye onboarding involves a setup call and a $1,000 fee. Ominvo: sign up, connect your Google Business Profile, done. No sales call required.
              </p>
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 6 — WHO EACH TOOL IS FOR */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              Honest about who each tool is for.
            </h2>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            {/* Birdeye */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6 flex flex-col gap-4">
              <p className="text-white font-semibold text-lg">Birdeye</p>
              <span className="inline-flex w-fit items-center bg-amber-500/10 border border-amber-500/20 text-amber-400 text-xs font-semibold px-3 py-1 rounded-full">
                5+ locations
              </span>
              <p className="text-gray-400 text-sm leading-relaxed flex-1">
                Best for franchise operators, regional chains, and multi-location businesses with a dedicated marketing team. Overkill for a single location.
              </p>
              <a
                href="https://birdeye.com"
                target="_blank"
                rel="noopener noreferrer"
                className="text-xs text-gray-500 hover:text-gray-300 transition-colors"
              >
                birdeye.com →
              </a>
            </div>

            {/* Podium */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6 flex flex-col gap-4">
              <p className="text-white font-semibold text-lg">Podium</p>
              <span className="inline-flex w-fit items-center bg-amber-500/10 border border-amber-500/20 text-amber-400 text-xs font-semibold px-3 py-1 rounded-full">
                SMS-heavy businesses
              </span>
              <p className="text-gray-400 text-sm leading-relaxed flex-1">
                Best for auto dealerships, home services with inbound SMS leads, and businesses where text messaging is the primary customer channel.
              </p>
              <a
                href="https://www.podium.com"
                target="_blank"
                rel="noopener noreferrer"
                className="text-xs text-gray-500 hover:text-gray-300 transition-colors"
              >
                podium.com →
              </a>
            </div>

            {/* Ominvo */}
            <div className="bg-[#161616] border border-[#F5B84B]/30 rounded-2xl p-6 flex flex-col gap-4">
              <p className="text-[#F5B84B] font-semibold text-lg">Ominvo</p>
              <span className="inline-flex w-fit items-center bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs font-semibold px-3 py-1 rounded-full">
                Single-location small business
              </span>
              <p className="text-gray-400 text-sm leading-relaxed flex-1">
                Salons, restaurants, gyms, dental offices, med spas, auto services, home services. One location. Google reviews matter. Price matters.
              </p>
              <Link
                href="/waitlist"
                className="text-xs text-[#F5B84B] hover:text-[#e5a93b] transition-colors"
              >
                Join the waitlist →
              </Link>
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 7 — FINAL CTA */}
      <section className="px-4 sm:px-6 md:px-12 py-20 sm:py-28">
        <div className="max-w-3xl mx-auto text-center">
          <h2
            className="font-serif text-3xl sm:text-4xl md:text-5xl mb-5"
            style={GRADIENT_HEADING}
          >
            The math isn&apos;t close.
          </h2>
          <p className="text-gray-400 text-base sm:text-lg mb-10">
            Birdeye year one: $4,500+. Ominvo year one: $288. Same core features. No setup fee. No annual contract.
          </p>
          <div className="flex flex-col sm:flex-row gap-3 justify-center mb-6">
            <Link
              href="/waitlist"
              className="inline-block bg-[#F5B84B] text-black rounded-full px-9 py-4 text-base font-bold hover:bg-[#e5a93b] transition-colors"
            >
              Join the waitlist
            </Link>
            <Link
              href="/pricing"
              className="inline-block border border-white/20 text-white rounded-full px-9 py-4 text-base font-medium hover:bg-white/5 transition-colors"
            >
              See pricing
            </Link>
          </div>
          <p className="text-xs text-gray-500">
            Or start free on the Noob plan — no credit card required.
          </p>
        </div>
      </section>

      <SiteFooter />
    </div>
  )
}
