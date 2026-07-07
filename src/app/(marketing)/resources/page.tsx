import type { Metadata } from 'next'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import SunEffect from '@/components/home/SunEffect'
import FeaturedResources from '@/components/home/FeaturedResources'
import { getResourcesByCategory, getMoreResources } from '@/lib/resources'
import { RESOURCE_CATEGORIES, type ResourceCategory } from '@/lib/resources-types'
import ResourcesIndex from './ResourcesIndex'

export const metadata: Metadata = {
  title: 'Resources — Ominvo',
  description: 'Data-backed guides on Google reviews for single-location small businesses. Free, no signup, no fluff.',
  openGraph: {
    title: 'Resources — Ominvo',
    description: 'Data-backed guides on Google reviews for single-location small businesses. Free, no signup, no fluff.',
    url: 'https://ominvo.com/resources',
    type: 'website',
  },
}

export default function ResourcesPage() {
  const articleCounts = (Object.keys(RESOURCE_CATEGORIES) as ResourceCategory[]).reduce(
    (acc, cat) => {
      acc[cat] = getResourcesByCategory(cat).length
      return acc
    },
    {} as Record<ResourceCategory, number>
  )

  const moreResources = getMoreResources()

  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white overflow-hidden">
      <SiteHeader />

      {/* Hero */}
      <section className="relative pt-16 pb-12 md:pt-24 md:pb-16">
        <SunEffect />
        <div className="relative z-10 max-w-3xl mx-auto px-6 text-center">
          <h1
            className="font-serif text-4xl md:text-5xl font-bold leading-tight mb-4"
            style={{
              background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)',
              WebkitBackgroundClip: 'text',
              backgroundClip: 'text',
              color: 'transparent',
            }}
          >
            Everything we&apos;ve learned about Google reviews
          </h1>
          <p className="text-gray-400 text-base md:text-lg leading-relaxed max-w-2xl mx-auto">
            Data, playbooks, and the mistakes we made so you don&apos;t have to.
          </p>
        </div>
      </section>

      <FeaturedResources />

      <ResourcesIndex articleCounts={articleCounts} moreResources={moreResources} />

      <SiteFooter />
    </div>
  )
}
