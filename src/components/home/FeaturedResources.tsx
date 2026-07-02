import Link from 'next/link'
import { getFeaturedResources } from '@/lib/resources'
import { RESOURCE_CATEGORIES } from '@/lib/resources-types'

export default function FeaturedResources() {
  const articles = getFeaturedResources()

  return (
    <section className="max-w-6xl mx-auto px-6 py-20">
      <h2
        className="font-serif text-3xl md:text-4xl font-bold leading-tight text-center max-w-3xl mx-auto mb-12"
        style={{
          background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)',
          WebkitBackgroundClip: 'text',
          backgroundClip: 'text',
          color: 'transparent',
        }}
      >
        Four things about Google reviews we learned the expensive way. If you have a Google profile, one of them pays for itself.
      </h2>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
        {articles.map(article => {
          const cat = RESOURCE_CATEGORIES[article.category]
          return (
            <Link
              key={`${article.category}/${article.slug}`}
              href={`/resources/${article.slug}`}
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
              <p className="text-xs text-[#F5B84B] mt-4">Read →</p>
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
