import type { Metadata } from 'next'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import SunEffect from '@/components/home/SunEffect'
import { getArticlesByCategory, getFeaturedArticles } from '@/lib/help'
import { HELP_CATEGORIES, type HelpCategory } from '@/lib/help-types'
import HelpIndexClient from './HelpIndexClient'

export const metadata: Metadata = {
  title: 'Help center — Ominvo',
  description: 'Guides, answers, and walkthroughs for getting the most out of Ominvo.',
  openGraph: {
    title: 'Ominvo Help Center',
    description: 'Guides, answers, and walkthroughs for getting the most out of Ominvo.',
    url: 'https://ominvo.com/help',
    type: 'website',
  },
}

export default function HelpIndexPage() {
  const articleCounts = (Object.keys(HELP_CATEGORIES) as HelpCategory[]).reduce(
    (acc, cat) => {
      acc[cat] = getArticlesByCategory(cat).length
      return acc
    },
    {} as Record<HelpCategory, number>
  )

  const featuredArticles = getFeaturedArticles()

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
            How can we help?
          </h1>
          <p className="text-gray-400 text-base md:text-lg leading-relaxed max-w-2xl mx-auto">
            Guides, answers, and walkthroughs for getting the most out of Ominvo.
          </p>

          {/* Search placeholder */}
          <div className="mt-8 max-w-2xl mx-auto">
            <input
              type="text"
              placeholder="Search help articles..."
              disabled
              className="w-full rounded-xl bg-[#161616] border border-white/[0.12] px-5 py-4 text-sm text-gray-500 placeholder-gray-600 cursor-not-allowed opacity-60 focus:outline-none"
            />
            <p className="text-xs text-gray-500 mt-2">Search coming soon</p>
          </div>
        </div>
      </section>

      <HelpIndexClient articleCounts={articleCounts} featuredArticles={featuredArticles} />

      <SiteFooter />
    </div>
  )
}
