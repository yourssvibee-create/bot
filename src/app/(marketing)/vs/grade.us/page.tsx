import type { Metadata } from 'next'
import Link from 'next/link'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import SunEffect from '@/components/home/SunEffect'

export const metadata: Metadata = {
  title: 'Ominvo vs Grade.us: Built for Business Owners, Not Agencies',
  description:
    'Grade.us is a white-label review platform built for agencies reselling to clients. Ominvo is built for single-location business owners directly — $30/month, AI-native, no agency middleman.',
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

interface TableRowGradeus {
  feature: string
  gradeus: CellVal
  ominvo: CellVal
}

const TABLE_ROWS: TableRowGradeus[] = [
  { feature: 'Starting price',           gradeus: '~$110+/mo per location',      ominvo: '$30/mo' },
  { feature: 'Built for',                gradeus: 'Marketing agencies reselling', ominvo: 'Business owners directly' },
  { feature: 'White-label cost',         gradeus: 'Extra add-on',                ominvo: 'Not needed' },
  { feature: 'AI reply generation',      gradeus: false,                          ominvo: true },
  { feature: 'AI tone learning',         gradeus: false,                          ominvo: true },
  { feature: 'One-tap approval queue',   gradeus: false,                          ominvo: true },
  { feature: 'Instant review alerts',    gradeus: true,                           ominvo: true },
  { feature: 'Owner-first UX',           gradeus: '— (agency dashboard)',         ominvo: true },
  { feature: 'Agency reseller features', gradeus: true,                           ominvo: false },
  { feature: 'Setup complexity',         gradeus: 'Agency onboarding required',   ominvo: 'Sign up and go' },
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

export default function VsGradeUsPage() {
  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      {/* HERO */}
      <section className="relative px-4 sm:px-6 md:px-12 pt-20 sm:pt-28 pb-16 sm:pb-20 overflow-hidden">
        <SunEffect />
        <div className="relative z-10 max-w-4xl mx-auto text-center">
          <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] font-medium mb-4">
            Ominvo vs Grade.us
          </p>
          <h1
            className="font-serif text-4xl sm:text-5xl md:text-6xl leading-tight mb-6"
            style={GRADIENT_HEADING}
          >
            Grade.us was built for agencies. Ominvo was built for you.
          </h1>
          <p className="text-gray-400 text-base sm:text-lg max-w-2xl mx-auto mb-8 leading-relaxed">
            Grade.us is a white-label review platform designed for marketing agencies to resell to
            their clients. If you&apos;re the business owner — not an agency — you&apos;re paying
            for a reseller layer you don&apos;t need.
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
              Same categories. Same capabilities. Very different audiences.
            </p>
          </div>

          <div className="rounded-2xl border border-white/[0.08] overflow-hidden">
            {/* Header row */}
            <div className="grid grid-cols-3 bg-white/[0.04] px-4 py-3 border-b border-white/[0.08]">
              <p className="text-xs font-medium text-gray-500 uppercase tracking-wider">Feature</p>
              <p className="text-xs font-medium text-gray-500 uppercase tracking-wider text-center">Grade.us</p>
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
                  <TableCell val={row.gradeus} />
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
            Grade.us is a reseller platform. Ominvo is the product.
          </h2>
          <p className="text-gray-400 text-base sm:text-lg leading-relaxed">
            Grade.us makes its money by selling a review management dashboard to agencies, who then
            white-label it and charge their clients on top. If you&apos;re an agency, that model
            makes sense. If you&apos;re a salon owner, a restaurant owner, a dental office — you&apos;re
            not the customer Grade.us was designed for. You&apos;re the customer of someone else who
            bought Grade.us. Ominvo cuts that layer out. You&apos;re the customer, the product is
            built for you, and there&apos;s no agency in the middle marking up the price.
          </p>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 2 */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-3xl mx-auto">
          <h2 className="font-serif text-3xl sm:text-4xl mb-6" style={GRADIENT_HEADING}>
            AI-native vs not.
          </h2>
          <p className="text-gray-400 text-base sm:text-lg leading-relaxed mb-6">
            Grade.us was built before AI reply generation became table-stakes. It does review
            request workflows and aggregation well, but writing replies is on you. Ominvo generates
            draft replies in your tone, learns from edits, and queues 5-star auto-responses for
            one-tap approval — features that don&apos;t exist on Grade.us at any price. For a
            single-location business with no marketing team, that&apos;s the difference between
            responding to every review and responding to none.
          </p>
          <Link
            href="/features/ai-replies"
            className="text-[#F5B84B] text-sm hover:text-[#e5a93b] transition-colors"
          >
            See how AI replies work →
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
            Ready to cut out the middleman?
          </h2>
          <p className="text-gray-400 text-base sm:text-lg mb-10">
            Join business owners who switched from agency-resold tools and got direct access to
            AI-powered review management for a fraction of the price.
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
