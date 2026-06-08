import type { Metadata } from 'next'
import Link from 'next/link'
import { notFound } from 'next/navigation'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import HelpSidebar from '@/components/help/HelpSidebar'
import HelpBreadcrumbs from '@/components/help/HelpBreadcrumbs'
import { getArticlesByCategory } from '@/lib/help'
import { HELP_CATEGORIES, type HelpCategory } from '@/lib/help-types'

type PageProps = {
  params: Promise<{ category: string }>
}

export async function generateStaticParams() {
  return Object.keys(HELP_CATEGORIES).map(cat => ({ category: cat }))
}

export async function generateMetadata({ params }: PageProps): Promise<Metadata> {
  const { category } = await params
  if (!(category in HELP_CATEGORIES)) return { title: 'Help — Ominvo' }
  const cat = HELP_CATEGORIES[category as HelpCategory]
  return {
    title: `${cat.label} — Help — Ominvo`,
    description: cat.description,
  }
}

export default async function HelpCategoryPage({ params }: PageProps) {
  const { category } = await params

  if (!(category in HELP_CATEGORIES)) notFound()
  const catKey = category as HelpCategory
  const cat = HELP_CATEGORIES[catKey]
  const articles = getArticlesByCategory(catKey)

  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      <div className="max-w-6xl mx-auto px-6 py-12">
        <HelpBreadcrumbs
          items={[
            { label: 'Help', href: '/help' },
            { label: cat.label },
          ]}
        />

        <div className="grid grid-cols-1 md:grid-cols-[260px_1fr] gap-12">
          {/* Sidebar — hidden on mobile */}
          <aside className="hidden md:block">
            <HelpSidebar activeCategory={catKey} />
          </aside>

          {/* Main content */}
          <main>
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
                        href={`/help/${catKey}/${article.slug}`}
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
          </main>
        </div>
      </div>

      <SiteFooter />
    </div>
  )
}
