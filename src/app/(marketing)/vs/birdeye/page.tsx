import type { Metadata } from 'next'
import Link from 'next/link'
import { Building2, Layers, Users, Zap, MessageSquare, DollarSign } from 'lucide-react'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import SunEffect from '@/components/home/SunEffect'

export const metadata: Metadata = {
  title: 'Ominvo vs Birdeye — Why Small Businesses Are Switching',
  description:
    'Birdeye starts at $299/month with a $500–$1,500 setup fee. Ominvo starts free, no setup fee, no annual contract. See the full comparison.',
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

interface TableRow2 {
  feature: string
  birdeye: CellVal
  ominvo: CellVal
}

const TABLE_ROWS: TableRow2[] = [
  { feature: 'Starting price',              birdeye: '$299/mo',          ominvo: 'Free' },
  { feature: 'Setup fee',                   birdeye: '$500–$1,500',      ominvo: 'None' },
  { feature: 'Annual contract',             birdeye: 'Required',         ominvo: 'Month-to-month' },
  { feature: 'Year-one cost (1 location)',  birdeye: '$4,088–$5,088',    ominvo: '$0–$288' },
  { feature: 'Google review monitoring',    birdeye: true,               ominvo: true },
  { feature: 'Instant review alerts',       birdeye: true,               ominvo: true },
  { feature: 'AI reply drafting',           birdeye: true,               ominvo: true },
  { feature: 'AI replies in base price',    birdeye: true,               ominvo: true },
  { feature: 'Response rate tracking',      birdeye: true,               ominvo: true },
  { feature: 'Rating trend chart',          birdeye: true,               ominvo: true },
  { feature: 'Competitor tracking',         birdeye: 'Growth ($349/mo)', ominvo: 'GigaChad ($79/mo)' },
  { feature: 'Free tier',                   birdeye: false,              ominvo: true },
  { feature: 'Built for single location',   birdeye: false,              ominvo: true },
  { feature: 'No onboarding call required', birdeye: false,              ominvo: true },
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

export default function VsBirdeyePage() {
  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      {/* HERO */}
      <section className="relative px-4 sm:px-6 md:px-12 pt-20 sm:pt-28 pb-16 sm:pb-20 overflow-hidden">
        <SunEffect />
        <div className="relative z-10 max-w-4xl mx-auto text-center">
          <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] font-medium mb-4">
            Ominvo vs Birdeye
          </p>
          <h1
            className="font-serif text-4xl sm:text-5xl md:text-6xl leading-tight mb-6"
            style={GRADIENT_HEADING}
          >
            Birdeye costs $3,588/year minimum. Ominvo starts free.
          </h1>
          <p className="text-gray-400 text-base sm:text-lg max-w-2xl mx-auto mb-8 leading-relaxed">
            Birdeye was built for multi-location enterprise. If you run one salon, restaurant, gym,
            or dental office — you&apos;re paying for hundreds of features you&apos;ll never use.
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
              <p className="text-xs font-medium text-gray-500 uppercase tracking-wider text-center">Birdeye</p>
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
                  <TableCell val={row.birdeye} />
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

      {/* WHAT YOU'RE PAYING FOR AT BIRDEYE */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-10">
            <h2 className="font-serif text-3xl sm:text-4xl mb-4" style={GRADIENT_HEADING}>
              What you&apos;re paying for at Birdeye (that you&apos;ll never use)
            </h2>
            <p className="text-gray-400 text-base max-w-2xl mx-auto">
              Birdeye&apos;s pricing is built for 50-location franchise operators. As a single-location
              owner, you fund features designed for someone else.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            <div className="bg-[#161616] border border-white/[0.08] rounded-2xl p-6 flex flex-col gap-3">
              <div className="w-9 h-9 rounded-xl bg-white/[0.05] border border-white/[0.08] flex items-center justify-center">
                <Building2 size={16} className="text-gray-500" />
              </div>
              <p className="text-white font-semibold">Multi-location management</p>
              <p className="text-gray-500 text-sm leading-relaxed">
                Birdeye&apos;s core value prop is managing 10, 50, 100 locations at once. You have one.
              </p>
            </div>

            <div className="bg-[#161616] border border-white/[0.08] rounded-2xl p-6 flex flex-col gap-3">
              <div className="w-9 h-9 rounded-xl bg-white/[0.05] border border-white/[0.08] flex items-center justify-center">
                <Layers size={16} className="text-gray-500" />
              </div>
              <p className="text-white font-semibold">Enterprise integrations</p>
              <p className="text-gray-500 text-sm leading-relaxed">
                Salesforce, HubSpot, 3,000-seat CRM pipelines. Your CRM is your phone.
              </p>
            </div>

            <div className="bg-[#161616] border border-white/[0.08] rounded-2xl p-6 flex flex-col gap-3">
              <div className="w-9 h-9 rounded-xl bg-white/[0.05] border border-white/[0.08] flex items-center justify-center">
                <Users size={16} className="text-gray-500" />
              </div>
              <p className="text-white font-semibold">Dedicated onboarding team</p>
              <p className="text-gray-500 text-sm leading-relaxed">
                Hours of setup calls, training sessions, implementation docs. Ominvo takes 5 minutes.
              </p>
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* WHAT OMINVO GIVES YOU */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-10">
            <h2 className="font-serif text-3xl sm:text-4xl mb-4" style={GRADIENT_HEADING}>
              What Ominvo gives you instead
            </h2>
            <p className="text-gray-400 text-base max-w-2xl mx-auto">
              Everything you actually need. Nothing you don&apos;t. Starting free.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            <div className="bg-[#161616] border border-[#F5B84B]/20 rounded-2xl p-6 flex flex-col gap-3">
              <div className="w-9 h-9 rounded-xl bg-[#F5B84B]/10 border border-[#F5B84B]/20 flex items-center justify-center">
                <Zap size={16} className="text-[#F5B84B]" />
              </div>
              <p className="text-white font-semibold">Instant setup</p>
              <p className="text-gray-400 text-sm leading-relaxed">
                Connect your Google Business Profile, set your alert preferences, done. No calls, no
                contracts, no waiting.
              </p>
            </div>

            <div className="bg-[#161616] border border-[#F5B84B]/20 rounded-2xl p-6 flex flex-col gap-3">
              <div className="w-9 h-9 rounded-xl bg-[#F5B84B]/10 border border-[#F5B84B]/20 flex items-center justify-center">
                <MessageSquare size={16} className="text-[#F5B84B]" />
              </div>
              <p className="text-white font-semibold">AI replies that sound like you</p>
              <p className="text-gray-400 text-sm leading-relaxed">
                Ominvo drafts responses in your business&apos;s voice. One click to post. Customers
                can&apos;t tell the difference.
              </p>
            </div>

            <div className="bg-[#161616] border border-[#F5B84B]/20 rounded-2xl p-6 flex flex-col gap-3">
              <div className="w-9 h-9 rounded-xl bg-[#F5B84B]/10 border border-[#F5B84B]/20 flex items-center justify-center">
                <DollarSign size={16} className="text-[#F5B84B]" />
              </div>
              <p className="text-white font-semibold">Pricing that scales with you</p>
              <p className="text-gray-400 text-sm leading-relaxed">
                Start free. Upgrade to Chad at $30/mo when you&apos;re ready. Never pay for what you
                don&apos;t use.
              </p>
            </div>
          </div>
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
            Join small business owners who switched from Birdeye and cut their review management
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
