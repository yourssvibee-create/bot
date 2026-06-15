import type { Metadata } from 'next'
import Link from 'next/link'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import SunEffect from '@/components/home/SunEffect'

export const metadata: Metadata = {
  title: 'Ominvo vs Podium: Review Management Without the $300/Month Price Tag',
  description:
    'Podium charges $300–500/month on annual contracts built for multi-location businesses. Ominvo gives single-location owners AI-powered review management for $30/month, no contract.',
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

interface TableRowPodium {
  feature: string
  podium: CellVal
  ominvo: CellVal
}

const TABLE_ROWS: TableRowPodium[] = [
  { feature: 'Starting price',         podium: '~$300–500/mo',              ominvo: '$30/mo' },
  { feature: 'Annual commitment',       podium: 'Required',                  ominvo: 'No' },
  { feature: 'Setup fee',              podium: 'Often $500+',               ominvo: 'None' },
  { feature: 'Built for',             podium: 'Multi-location / agencies',  ominvo: 'Single-location SMBs' },
  { feature: 'AI reply generation',    podium: false,                        ominvo: true },
  { feature: 'AI tone learning',       podium: false,                        ominvo: true },
  { feature: 'One-tap approval queue', podium: false,                        ominvo: true },
  { feature: 'Instant review alerts',  podium: true,                         ominvo: true },
  { feature: 'SMS review requests',    podium: '✓ (core product)',           ominvo: '✓ (GigaChad)' },
  { feature: 'Team members',           podium: true,                         ominvo: '✓ (GigaChad)' },
  { feature: 'Contract required',      podium: 'Yes',                        ominvo: 'No' },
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

export default function VsPodiumPage() {
  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      {/* HERO */}
      <section className="relative px-4 sm:px-6 md:px-12 pt-20 sm:pt-28 pb-16 sm:pb-20 overflow-hidden">
        <SunEffect />
        <div className="relative z-10 max-w-4xl mx-auto text-center">
          <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] font-medium mb-4">
            Ominvo vs Podium
          </p>
          <h1
            className="font-serif text-4xl sm:text-5xl md:text-6xl leading-tight mb-6"
            style={GRADIENT_HEADING}
          >
            Podium starts at $3,600/year. Ominvo starts free.
          </h1>
          <p className="text-gray-400 text-base sm:text-lg max-w-2xl mx-auto mb-8 leading-relaxed">
            Podium was designed for multi-location businesses and agencies. If you run one salon,
            restaurant, gym, or auto shop — you&apos;re paying enterprise prices for enterprise
            complexity you don&apos;t need.
          </p>
          <div className="flex flex-col sm:flex-row gap-3 justify-center">
            <Link
              href="/signup"
              className="inline-block bg-[#F5B84B] text-black rounded-full px-7 py-3.5 text-sm font-bold hover:bg-[#e5a93b] transition-colors"
            >
              Start free — no credit card
            </Link>
            <Link
              href="/pricing"
              className="inline-block border border-white/20 text-white rounded-full px-7 py-3.5 text-sm font-medium hover:bg-white/5 transition-colors"
            >
              See pricing
            </Link>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* COMPARISON TABLE */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-3xl mx-auto">
          <div className="text-center mb-10">
            <h2 className="font-serif text-3xl sm:text-4xl mb-4" style={GRADIENT_HEADING}>
              Feature-by-feature comparison.
            </h2>
            <p className="text-gray-400 text-base max-w-xl mx-auto">
              Same categories. Same capabilities. Very different price tags.
            </p>
          </div>

          <div className="rounded-2xl border border-white/[0.08] overflow-hidden">
            {/* Header row */}
            <div className="grid grid-cols-3 bg-white/[0.04] px-4 py-3 border-b border-white/[0.08]">
              <p className="text-xs font-medium text-gray-500 uppercase tracking-wider">Feature</p>
              <p className="text-xs font-medium text-gray-500 uppercase tracking-wider text-center">Podium</p>
              <p className="text-xs font-medium text-[#F5B84B] uppercase tracking-wider text-center">Ominvo</p>
            </div>

            {/* Data rows */}
            {TABLE_ROWS.map((row, i) => (
              <div
                key={row.feature}
                className={`grid grid-cols-3 px-4 py-3.5 border-b border-white/[0.06] last:border-b-0 ${i % 2 === 0 ? 'bg-white/[0.01]' : 'bg-transparent'}`}
              >
                <p className="text-sm text-gray-300">{row.feature}</p>
                <div className="flex justify-center">
                  <TableCell val={row.podium} />
                </div>
                <div className="flex justify-center">
                  <TableCell val={row.ominvo} isOminvo />
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 1 */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-3xl mx-auto">
          <h2 className="font-serif text-3xl sm:text-4xl mb-6" style={GRADIENT_HEADING}>
            Podium is a texting platform that added reviews. Ominvo is a review platform, full stop.
          </h2>
          <p className="text-gray-400 text-base sm:text-lg leading-relaxed">
            Podium built its business on business texting, webchat, and payments. Reviews are one
            tab among many. Ominvo does one thing: helps single-location businesses get more Google
            reviews and respond to them better with AI. No bloat, no upsells, no account manager
            pushing you to add seats.
          </p>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 2 */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-3xl mx-auto">
          <h2 className="font-serif text-3xl sm:text-4xl mb-6" style={GRADIENT_HEADING}>
            The math is straightforward.
          </h2>
          <p className="text-gray-400 text-base sm:text-lg leading-relaxed mb-6">
            Podium&apos;s entry tier runs $300–500/month on a 12-month contract — $3,600–6,000 per
            year before setup fees. Ominvo Chad is $30/month or $288/year. For a single-location
            business that wants better Google reviews, the ROI math is not close.
          </p>
          <Link
            href="/roi-calculator"
            className="text-[#F5B84B] text-sm hover:text-[#e5a93b] transition-colors"
          >
            Run the numbers yourself →
          </Link>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* BOTTOM CTA */}
      <section className="px-4 sm:px-6 md:px-12 py-20 sm:py-28">
        <div className="max-w-3xl mx-auto text-center">
          <h2
            className="font-serif text-3xl sm:text-4xl md:text-5xl mb-5"
            style={GRADIENT_HEADING}
          >
            Ready to stop overpaying?
          </h2>
          <p className="text-gray-400 text-base sm:text-lg mb-10">
            Join small business owners who switched from Podium and cut their review management
            cost by 90%.
          </p>
          <div className="flex flex-col sm:flex-row gap-3 justify-center">
            <Link
              href="/signup"
              className="inline-block bg-[#F5B84B] text-black rounded-full px-9 py-4 text-base font-bold hover:bg-[#e5a93b] transition-colors"
            >
              Start free today
            </Link>
            <Link
              href="/pricing"
              className="inline-block border border-white/20 text-white rounded-full px-9 py-4 text-base font-medium hover:bg-white/5 transition-colors"
            >
              Compare all plans
            </Link>
          </div>
        </div>
      </section>

      <SiteFooter />
    </div>
  )
}
