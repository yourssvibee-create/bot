import type { Metadata } from 'next'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import SupportForm from './SupportForm'

export const metadata: Metadata = {
  title: 'Get support — Ominvo',
  description: 'Contact Ominvo support. Send us a message and we\'ll reply within one business day.',
}

const GRADIENT_HEADING = {
  background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)',
  WebkitBackgroundClip: 'text' as const,
  backgroundClip: 'text' as const,
  color: 'transparent' as const,
}

export default function SupportPage() {
  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      <section className="px-4 sm:px-6 md:px-12 pt-20 sm:pt-28 pb-12 sm:pb-16">
        <div className="max-w-2xl mx-auto text-center">
          <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] font-medium mb-4">Support</p>
          <h1
            className="font-serif text-4xl sm:text-5xl leading-tight mb-5"
            style={GRADIENT_HEADING}
          >
            How can we help?
          </h1>
          <p className="text-gray-400 text-base sm:text-lg">
            Fill in the form below and we&apos;ll reply within one business day.
          </p>
        </div>
      </section>

      <section className="px-4 sm:px-6 md:px-12 pb-24">
        <div className="max-w-xl mx-auto">
          <SupportForm />
        </div>
      </section>

      <SiteFooter />
    </div>
  )
}
