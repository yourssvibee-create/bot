import Link from 'next/link'
import { getFeaturedResources } from '@/lib/resources'
import { RESOURCE_CATEGORIES } from '@/lib/resources-types'

export default function FeaturedResources() {
  const articles = getFeaturedResources()

  return (
    <section className="max-w-6xl mx-auto px-6 py-24">
      <div className="mx-auto max-w-4xl text-center mb-16">
        <h2
          className="font-serif text-3xl md:text-4xl font-bold leading-tight"
          style={{
            background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)',
            WebkitBackgroundClip: 'text',
            backgroundClip: 'text',
            color: 'transparent',
          }}
        >
          Four things about Google reviews we learned the expensive way.
        </h2>
        <p className="text-center text-gray-400 mb-4">
          If you have a Google profile, one of them pays for itself.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {articles.map(article => {
          const cat = RESOURCE_CATEGORIES[article.category]
          return (
            <Link
              key={`${article.category}/${article.slug}`}
              href={`/resources/${article.slug}`}
              className="block bg-[#161616] border border-white/[0.08] rounded-2xl p-7 relative hover:border-[#F5B84B]/30 transition-colors group"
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
              <p className="font-serif text-lg font-semibold text-white group-hover:text-[#F5B84B] transition-colors">
                {article.title}
              </p>
              <p className="text-sm text-gray-400 leading-relaxed mt-2 line-clamp-4">
                {article.excerpt}
              </p>
              <p className="text-xs text-[#F5B84B] mt-8">Read →</p>
            </Link>
          )
        })}
      </div>

      <div className="mt-10 text-center">
        <Link
          href="/resources"
          className="inline-flex items-center gap-2 px-6 py-3 bg-[#F5B84B] text-black text-sm font-semibold rounded-full hover:bg-[#e5a93b] transition-colors"
        >
          See all articles
        </Link>
      </div>
    </section>
  )
}
