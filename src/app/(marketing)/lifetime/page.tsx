import type { Metadata } from 'next'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import LifetimeClient from './LifetimeClient'

// FLIP TO false ON JULY 23 LAUNCH DAY
const PRE_LAUNCH = false

export const metadata: Metadata = {
  title: 'Ominvo Lifetime Deal — AI Review Management, No Monthly Fees',
  description:
    'Pay once. AI-drafted replies to every Google review your business gets. 50 replies/month, 1 location, Google only. No subscription, no surprises.',
}

export default function LifetimePage() {
  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />
      <LifetimeClient preLaunch={PRE_LAUNCH} />
      <SiteFooter variant="lifetime" />
    </div>
  )
}
