import type { Metadata } from 'next'
import Link from 'next/link'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import SunEffect from '@/components/home/SunEffect'

export const metadata: Metadata = {
  title: "Ominvo vs ReviewTrackers: Review Management Without a Sales Call",
  description:
    "ReviewTrackers won't quote you a price without a sales call — it's built for enterprise franchises and reporting teams. Ominvo gives single-location owners AI-powered review management for $30/month, no contract, no call required.",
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

interface TableRowReviewTrackers {
  feature: string
  reviewtrackers: CellVal
  ominvo: CellVal
}

const TABLE_ROWS: TableRowReviewTrackers[] = [
  { feature: 'Starting price',         reviewtrackers: 'Custom pricing (quote required)', ominvo: '$30/mo' },
  { feature: 'Pricing model',          reviewtrackers: 'Custom quote',                    ominvo: '$30/mo flat' },
  { feature: 'Setup process',          reviewtrackers: 'Sales call required',             ominvo: 'Self-serve signup' },
  { feature: 'Built for',              reviewtrackers: 'Multi-location / franchises',     ominvo: 'Single-location SMBs' },
  { feature: 'AI reply generation',    reviewtrackers: false,                              ominvo: true },
  { feature: 'AI tone learning',       reviewtrackers: false,                              ominvo: true },
  { feature: 'One-tap approval queue', reviewtrackers: false,                              ominvo: true },
  { feature: 'Instant review alerts',  reviewtrackers: true,                               ominvo: true },
  { feature: 'SMS review requests',    reviewtrackers: true,                               ominvo: '✓ (GigaChad)' },
  { feature: 'Team members',           reviewtrackers: true,                               ominvo: '✓ (GigaChad)' },
  { feature: 'Contract required',      reviewtrackers: 'Annual — likely',                  ominvo: 'No' },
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

export default function VsReviewTrackersPage() {
  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      {/* HERO */}
      <section className="relative px-4 sm:px-6 md:px-12 pt-20 sm:pt-28 pb-16 sm:pb-20 overflow-hidden">
        <SunEffect />
        <div className="relative z-10 max-w-4xl mx-auto text-center">
          <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] font-medium mb-4">
            Ominvo vs ReviewTrackers
          </p>
          <h1
            className="font-serif text-4xl sm:text-5xl md:text-6xl leading-tight mb-6"
            style={GRADIENT_HEADING}
          >
            ReviewTrackers won&apos;t show you the price. Ominvo starts free.
          </h1>
          <p className="text-gray-400 text-base sm:text-lg max-w-2xl mx-auto mb-8 leading-relaxed">
            ReviewTrackers was built for franchise groups and enterprise reporting teams. If you run
            one location — a salon, restaurant, gym, or clinic — you&apos;ll sit through a sales
            call before you even see a number. Ominvo is $30/month, no call required.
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
              Same categories. Very different buyers. Very different prices.
            </p>
          </div>

          <div className="rounded-2xl border border-white/[0.08] overflow-hidden">
            {/* Header row */}
            <div className="grid grid-cols-3 bg-white/[0.04] px-4 py-3 border-b border-white/[0.08]">
              <p className="text-xs font-medium text-gray-500 uppercase tracking-wider">Feature</p>
              <p className="text-xs font-medium text-gray-500 uppercase tracking-wider text-center">ReviewTrackers</p>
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
                  <TableCell val={row.reviewtrackers} />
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
            ReviewTrackers is a reporting platform. Ominvo is a growth tool.
          </h2>
          <p className="text-gray-400 text-base sm:text-lg leading-relaxed">
            ReviewTrackers built their product for enterprise teams that need dashboards,
            cross-location analytics, and reporting exports for stakeholders. It&apos;s powerful for
            that use case. But if you run one location and want more five-star reviews — not pivot
            tables — it&apos;s the wrong tool at the wrong price for the wrong buyer. Ominvo does one
            thing: helps single-location owners get more reviews and respond to them with AI, without
            an onboarding call or a custom quote.
          </p>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 2 */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-3xl mx-auto">
          <h2 className="font-serif text-3xl sm:text-4xl mb-6" style={GRADIENT_HEADING}>
            A sales call before a price tag is a red flag.
          </h2>
          <p className="text-gray-400 text-base sm:text-lg leading-relaxed mb-6">
            When a vendor won&apos;t publish pricing, it means the price is either variable, high,
            or tied to a negotiation you&apos;re meant to lose. ReviewTrackers uses a custom-quote
            model — you submit a form, wait for an SDR to reach out, and find out the number after
            a sales call you didn&apos;t ask for. Ominvo&apos;s pricing is on the website. No call.
            No form. No waiting.
          </p>
          <Link
            href="/pricing"
            className="text-[#F5B84B] text-sm hover:text-[#e5a93b] transition-colors"
          >
            See Ominvo pricing →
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
            Ready to skip the sales call?
          </h2>
          <p className="text-gray-400 text-base sm:text-lg mb-10">
            Single-location owners don&apos;t need an enterprise contract. Start free today — no
            quote, no call, no commitment.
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
