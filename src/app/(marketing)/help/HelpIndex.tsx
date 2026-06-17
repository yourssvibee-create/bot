import Link from 'next/link'
import {
  Rocket,
  CreditCard,
  MessageSquare,
  Plug,
  Shield,
  type LucideIcon,
} from 'lucide-react'
import { HELP_CATEGORIES, type HelpCategory } from '@/lib/help-types'
import type { HelpArticleMeta } from '@/lib/help-types'

const ICON_MAP: Record<string, LucideIcon> = {
  rocket: Rocket,
  'credit-card': CreditCard,
  'message-square': MessageSquare,
  plug: Plug,
  shield: Shield,
}

type Props = {
  articleCounts: Record<HelpCategory, number>
  featuredArticles: HelpArticleMeta[]
}

export default function HelpIndex({ articleCounts, featuredArticles }: Props) {
  return (
    <>
      {/* Category grid */}
      <section className="max-w-5xl mx-auto px-6 mt-16">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {(Object.keys(HELP_CATEGORIES) as HelpCategory[]).map(catKey => {
            const cat = HELP_CATEGORIES[catKey]
            const Icon = ICON_MAP[cat.icon] ?? Rocket
            const count = articleCounts[catKey] ?? 0
            return (
              <Link
                key={catKey}
                href={`/help/${catKey}`}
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

      {/* Featured / Popular articles */}
      {featuredArticles.length > 0 && (
        <section className="max-w-5xl mx-auto px-6 mt-24 mb-24">
          <h2 className="font-serif text-2xl font-medium text-white mb-8">Popular articles</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {featuredArticles.map(article => {
              const cat = HELP_CATEGORIES[article.category]
              return (
                <Link
                  key={`${article.category}/${article.slug}`}
                  href={`/help/${article.category}/${article.slug}`}
                  className="block p-6 rounded-2xl bg-white/[0.03] border border-white/10 hover:border-[#F5B84B]/30 transition-colors group"
                >
                  <span className="inline-block text-[10px] uppercase tracking-wide text-[#F5B84B] bg-[#F5B84B]/10 border border-[#F5B84B]/20 px-2 py-0.5 rounded-full mb-3">
                    {cat.label}
                  </span>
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
      {/* Still need help */}
      <section className="max-w-5xl mx-auto px-6 mt-24 mb-24">
        <div className="rounded-2xl bg-white/[0.03] border border-white/10 px-8 py-12 text-center">
          <h2 className="font-serif text-2xl font-medium text-white mb-3">Still need help?</h2>
          <p className="text-gray-400 text-sm leading-relaxed mb-8 max-w-md mx-auto">
            Can&apos;t find the answer here? Send us a message and we&apos;ll reply within one business day.
          </p>
          <Link
            href="/support"
            className="inline-flex items-center gap-2 px-6 py-3 bg-[#F5B84B] text-black text-sm font-semibold rounded-full hover:bg-[#e5a93b] transition-colors"
          >
            Get help →
          </Link>
        </div>
      </section>
    </>
  )
}
