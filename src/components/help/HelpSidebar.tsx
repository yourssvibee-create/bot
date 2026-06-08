import Link from 'next/link'
import { getAllArticlesMeta } from '@/lib/help'
import { HELP_CATEGORIES, type HelpCategory } from '@/lib/help-types'

type Props = {
  activeCategory?: HelpCategory
  activeSlug?: string
}

export default function HelpSidebar({ activeCategory, activeSlug }: Props) {
  const allArticles = getAllArticlesMeta()

  return (
    <nav className="sticky top-24 max-h-[calc(100vh-8rem)] overflow-y-auto space-y-6">
      {(Object.keys(HELP_CATEGORIES) as HelpCategory[]).map(catKey => {
        const cat = HELP_CATEGORIES[catKey]
        const articles = allArticles.filter(a => a.category === catKey)
        if (articles.length === 0) return null
        return (
          <div key={catKey}>
            <p className="text-[11px] uppercase tracking-wide text-gray-500 font-semibold mb-2 px-3">
              {cat.label}
            </p>
            <ul className="space-y-0.5">
              {articles.map(article => {
                const isActive = activeCategory === catKey && activeSlug === article.slug
                return (
                  <li key={article.slug}>
                    <Link
                      href={`/help/${catKey}/${article.slug}`}
                      className={`block text-sm px-3 py-1 rounded-md transition-colors ${
                        isActive
                          ? 'text-[#F5B84B] bg-[#F5B84B]/8'
                          : 'text-gray-400 hover:text-white'
                      }`}
                    >
                      {article.title}
                    </Link>
                  </li>
                )
              })}
            </ul>
          </div>
        )
      })}
    </nav>
  )
}
