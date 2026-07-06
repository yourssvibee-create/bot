import type { Metadata } from 'next'
import { notFound } from 'next/navigation'
import { MDXRemote } from 'next-mdx-remote/rsc'
import rehypeHighlight from 'rehype-highlight'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import RelatedReading from '@/components/resources/RelatedReading'
import { ArticleTOC } from '@/components/resources/ArticleTOC'
import { getResourceBySlug, getAllResourcesMeta } from '@/lib/resources'
import { RESOURCE_CATEGORIES } from '@/lib/resources-types'

// highlight.js GitHub Dark theme — loaded once at module level
import 'highlight.js/styles/github-dark.css'

type PageProps = {
  params: Promise<{ slug: string }>
}

export async function generateStaticParams() {
  return getAllResourcesMeta().map(article => ({ slug: article.slug }))
}

export async function generateMetadata({ params }: PageProps): Promise<Metadata> {
  const { slug } = await params
  const article = getResourceBySlug(slug)
  if (!article) return { title: 'Article not found — Ominvo' }

  return {
    title: `${article.title} — Ominvo`,
    description: article.excerpt,
  }
}

function formatDate(iso: string): string {
  return new Date(iso).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  })
}

export default async function ResourceArticlePage({ params }: PageProps) {
  const { slug } = await params
  const article = getResourceBySlug(slug)
  if (!article) notFound()

  const cat = RESOURCE_CATEGORIES[article.category]

  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      <div className="max-w-5xl mx-auto px-6 py-16">
        <div className="flex gap-12 items-start justify-center">
          <article className="max-w-3xl min-w-0">
            <span className="inline-block text-[10px] uppercase tracking-wide text-[#F5B84B] bg-[#F5B84B]/10 border border-[#F5B84B]/20 px-2 py-0.5 rounded-full mb-5">
              {cat.label}
            </span>

            <h1
              className="font-serif text-3xl md:text-5xl font-bold leading-tight mb-6"
              style={{
                background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)',
                WebkitBackgroundClip: 'text',
                backgroundClip: 'text',
                color: 'transparent',
              }}
            >
              {article.title}
            </h1>

            <div className="flex items-center gap-3 text-sm text-gray-500 mb-12 pb-6 border-b border-white/10">
              <span>Last updated {formatDate(article.lastUpdated)}</span>
              <span className="w-1 h-1 rounded-full bg-gray-600"></span>
              <span>{article.readingTimeText}</span>
            </div>

            <div className="blog-prose">
              <MDXRemote
                source={article.content}
                options={{
                  mdxOptions: {
                    rehypePlugins: [rehypeHighlight],
                  },
                }}
              />
            </div>
          </article>

          <ArticleTOC />
        </div>
      </div>

      <RelatedReading
        currentSlug={article.slug}
        currentCategory={article.category}
      />

      <SiteFooter />
    </div>
  )
}
