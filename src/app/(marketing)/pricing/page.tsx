import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import PricingClient from './PricingClient'

// FLIP TO false ON JULY 23 LAUNCH DAY
const PRE_LAUNCH = false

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
              Save 20% with annual billing — now available
            </span>
          </div>
        </div>
      </section>

      {/* GOLD DIVIDER */}
      <div className="max-w-5xl mx-auto px-4 sm:px-6 md:px-12">
        <div className="w-full h-px bg-gradient-to-r from-transparent via-[#F5B84B]/40 to-transparent" />
      </div>

      <PricingClient preLaunch={PRE_LAUNCH} />

      <SiteFooter />
    </div>
  )
}
