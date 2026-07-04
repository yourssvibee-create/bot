import Link from 'next/link'
import { getResourcesByCategory, getFeaturedResources } from '@/lib/resources'
import { RESOURCE_CATEGORIES, type ResourceCategory, type ResourceArticleMeta } from '@/lib/resources-types'

interface RelatedReadingProps {
  currentSlug: string
  currentCategory: ResourceCategory
}

export default function RelatedReading({ currentSlug, currentCategory }: RelatedReadingProps) {
  const sameCategory = getResourcesByCategory(currentCategory).filter(a => a.slug !== currentSlug)

  const articles: ResourceArticleMeta[] = [...sameCategory]

  if (articles.length < 3) {
    const usedSlugs = new Set([currentSlug, ...articles.map(a => a.slug)])
    const topUp = getFeaturedResources().filter(a => !usedSlugs.has(a.slug))
    articles.push(...topUp.slice(0, 3 - articles.length))
  }

  if (articles.length === 0) return null

  return (
    <section className="max-w-5xl mx-auto px-6 mt-16 mb-24">
      <h2 className="font-serif text-2xl font-medium text-white mb-8">
        Related reading
      </h2>
      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-5">
        {articles.map(article => {
          const cat = RESOURCE_CATEGORIES[article.category]
          return (
            <Link
              key={`${article.category}/${article.slug}`}
              href={`/resources/${article.slug}`}
              className="block p-6 rounded-2xl bg-white/[0.03] border border-white/10 hover:border-[#F5B84B]/30 transition-colors group"
            >
              <div className="flex items-center gap-2 mb-3">
                <span className="inline-block text-[10px] uppercase tracking-wide text-[#F5B84B] bg-[#F5B84B]/10 border border-[#F5B84B]/20 px-2 py-0.5 rounded-full">
                  {cat.label}
                </span>
                <span className="w-1 h-1 rounded-full bg-gray-600"></span>
                <span className="text-[10px] text-gray-500 uppercase tracking-wide">
                  {article.readingTimeText}
                </span>
              </div>
              <p className="text-sm font-medium text-white group-hover:text-[#F5B84B] transition-colors">
                {article.title}
              </p>
              <p className="text-xs text-gray-500 leading-relaxed mt-2 line-clamp-2">
                {article.excerpt}
              </p>
            </Link>
          )
        })}
      </div>
    </section>
  )
}
