import Link from 'next/link'
import {
  Lightbulb,
  ShieldAlert,
  TrendingUp,
  type LucideIcon,
} from 'lucide-react'
import { RESOURCE_CATEGORIES, type ResourceCategory } from '@/lib/resources-types'
import { getMoreResources } from '@/lib/resources'

const ICON_MAP: Record<string, LucideIcon> = {
  Lightbulb,
  ShieldAlert,
  TrendingUp,
}

type Props = {
  articleCounts: Record<ResourceCategory, number>
}

export default function ResourcesIndex({ articleCounts }: Props) {
  const moreResources = getMoreResources()

  return (
    <>
      {/* Category grid */}
      <section className="max-w-5xl mx-auto px-6 mt-16">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {(Object.keys(RESOURCE_CATEGORIES) as ResourceCategory[]).map(catKey => {
            const cat = RESOURCE_CATEGORIES[catKey]
            const Icon = ICON_MAP[cat.icon] ?? Lightbulb
            const count = articleCounts[catKey] ?? 0
            return (
              <Link
                key={catKey}
                href={`/resources/category/${catKey}`}
                className="block rounded-2xl bg-white/[0.03] border border-white/10 hover:border-[#F5B84B]/40 p-7 transition-colors group"
              >
                <Icon size={32} className="text-[#F5B84B]" />
                <h2 className="font-serif text-[20px] font-medium text-white mt-5">
                  {cat.label}
                </h2>
                <p className="text-gray-400 text-sm leading-relaxed mt-2">
                  {cat.description}
                </p>
                <p className="text-gray-500 text-xs mt-5">
                  {count} {count === 1 ? 'article' : 'articles'}
                </p>
              </Link>
            )
          })}
        </div>
      </section>

      {/* More articles */}
      {moreResources.length > 0 && (
        <section className="max-w-5xl mx-auto px-6 mt-24 mb-24">
          <h2 className="font-serif text-2xl font-medium text-white mb-8">More articles</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
            {moreResources.map(article => {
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
      )}

      {/* CTA */}
      <section className="max-w-5xl mx-auto px-6 mt-24 mb-24">
        <div className="rounded-2xl bg-white/[0.03] border border-white/10 px-8 py-12 text-center">
          <p className="text-gray-300 text-base mb-6">Ready to stop drafting replies by hand?</p>
          <Link
            href="/pricing"
            className="inline-flex items-center gap-2 px-6 py-3 bg-[#F5B84B] text-black text-sm font-semibold rounded-full hover:bg-[#e5a93b] transition-colors"
          >
            See pricing
          </Link>
        </div>
      </section>
    </>
  )
}
