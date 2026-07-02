import type { Metadata } from 'next'
import Link from 'next/link'
import { notFound } from 'next/navigation'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import { getResourcesByCategory } from '@/lib/resources'
import { RESOURCE_CATEGORIES, type ResourceCategory } from '@/lib/resources-types'

type PageProps = {
  params: Promise<{ slug: string }>
}

export async function generateStaticParams() {
  return Object.keys(RESOURCE_CATEGORIES).map(slug => ({ slug }))
}

export async function generateMetadata({ params }: PageProps): Promise<Metadata> {
  const { slug } = await params
  if (!(slug in RESOURCE_CATEGORIES)) return { title: 'Resources — Ominvo' }
  const cat = RESOURCE_CATEGORIES[slug as ResourceCategory]
  return {
    title: `${cat.label} — Resources — Ominvo`,
    description: cat.description,
  }
}

export default async function ResourceCategoryPage({ params }: PageProps) {
  const { slug } = await params

  if (!(slug in RESOURCE_CATEGORIES)) notFound()
  const catKey = slug as ResourceCategory
  const cat = RESOURCE_CATEGORIES[catKey]
  const articles = getResourcesByCategory(catKey)

  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      <div className="max-w-3xl mx-auto px-6 py-16">
        <Link
          href="/resources"
          className="inline-flex items-center gap-1 text-xs text-gray-500 hover:text-[#F5B84B] transition-colors mb-8 group"
        >
          <span className="group-hover:-translate-x-0.5 transition-transform">←</span>
          <span>All resources</span>
        </Link>

        <h1 className="font-serif text-4xl font-bold text-white">{cat.label}</h1>
        <p className="text-gray-400 text-lg mt-3">{cat.description}</p>

        {articles.length === 0 ? (
          <p className="text-gray-500 text-sm mt-12">No articles in this category yet.</p>
        ) : (
          <div className="mt-12 divide-y divide-white/10">
            {articles.map(article => (
              <div key={article.slug} className="py-6 flex items-start justify-between gap-8">
                <div className="flex-1 min-w-0">
                  <Link
                    href={`/resources/${article.slug}`}
                    className="font-serif text-lg text-white hover:text-[#F5B84B] transition-colors"
                  >
                    {article.title}
                  </Link>
                  <p className="text-gray-400 text-sm mt-2 leading-relaxed">
                    {article.excerpt}
                  </p>
                </div>
                <span className="flex-shrink-0 text-xs text-gray-500 pt-1 whitespace-nowrap">
                  {article.readingTimeText}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>

      <SiteFooter />
    </div>
  )
}
