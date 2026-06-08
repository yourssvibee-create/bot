import type { Metadata } from 'next'
import { notFound } from 'next/navigation'
import { MDXRemote } from 'next-mdx-remote/rsc'
import rehypeHighlight from 'rehype-highlight'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import HelpSidebar from '@/components/help/HelpSidebar'
import HelpBreadcrumbs from '@/components/help/HelpBreadcrumbs'
import ArticleFooter from '@/components/help/ArticleFooter'
import { getArticleBySlug, getAllArticlePaths, getAdjacentArticles } from '@/lib/help'
import { HELP_CATEGORIES, type HelpCategory } from '@/lib/help-types'

import 'highlight.js/styles/github-dark.css'

type PageProps = {
  params: Promise<{ category: string; slug: string }>
}

export async function generateStaticParams() {
  return getAllArticlePaths().map(({ category, slug }) => ({ category, slug }))
}

export async function generateMetadata({ params }: PageProps): Promise<Metadata> {
  const { category, slug } = await params
  const article = getArticleBySlug(category, slug)
  if (!article) return { title: 'Article not found — Ominvo' }
  return {
    title: `${article.title} — Help — Ominvo`,
    description: article.excerpt,
    openGraph: {
      title: article.title,
      description: article.excerpt,
      url: `https://ominvo.com/help/${article.category}/${article.slug}`,
      type: 'article',
      publishedTime: article.lastUpdated,
    },
  }
}

function formatDate(iso: string): string {
  return new Date(iso).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  })
}

export default async function HelpArticlePage({ params }: PageProps) {
  const { category, slug } = await params

  const article = getArticleBySlug(category, slug)
  if (!article || article.category !== category) notFound()

  const catKey = article.category as HelpCategory
  const cat = HELP_CATEGORIES[catKey]
  const { prev, next } = getAdjacentArticles(catKey, slug)

  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      <div className="max-w-6xl mx-auto px-6 py-12">
        <HelpBreadcrumbs
          items={[
            { label: 'Help', href: '/help' },
            { label: cat.label, href: `/help/${catKey}` },
            { label: article.title },
          ]}
        />

        <div className="grid grid-cols-1 md:grid-cols-[260px_1fr] gap-12">
          {/* Sidebar — hidden on mobile */}
          <aside className="hidden md:block">
            <HelpSidebar activeCategory={catKey} activeSlug={slug} />
          </aside>

          {/* Article content */}
          <div className="max-w-2xl">
            <h1 className="font-serif text-4xl md:text-[40px] font-semibold text-white leading-tight">
              {article.title}
            </h1>
            <p className="text-gray-400 text-base mt-3 leading-relaxed">
              {article.excerpt}
            </p>

            {/* Metadata row */}
            <div className="flex items-center gap-4 mt-6 text-xs text-gray-500">
              <span>{article.readingTimeText}</span>
              <span className="w-1 h-1 rounded-full bg-gray-600" />
              <span>Updated {formatDate(article.lastUpdated)}</span>
            </div>

            {/* MDX body */}
            <article className="help-prose mt-12">
              <MDXRemote
                source={article.content}
                options={{
                  mdxOptions: {
                    rehypePlugins: [rehypeHighlight],
                  },
                }}
              />
            </article>

            <ArticleFooter
              prev={prev ? { title: prev.title, slug: prev.slug, category: prev.category } : null}
              next={next ? { title: next.title, slug: next.slug, category: next.category } : null}
              lastUpdated={article.lastUpdated}
            />
          </div>
        </div>
      </div>

      <SiteFooter />
    </div>
  )
}
