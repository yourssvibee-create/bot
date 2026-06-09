import type { Metadata } from 'next'
import Link from 'next/link'
import { notFound } from 'next/navigation'
import { MDXRemote } from 'next-mdx-remote/rsc'
import rehypeHighlight from 'rehype-highlight'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import { getPostBySlug, getAllSlugs, getAdjacentPosts, CATEGORIES } from '@/lib/blog'

// highlight.js GitHub Dark theme — loaded once at module level
import 'highlight.js/styles/github-dark.css'
import { PriceCompareBar, PieChart, LineChart, CompareTable, StatCallout } from '@/components/blog/BlogCharts'

type PageProps = {
  params: Promise<{ slug: string }>
}

// Pre-render every post at build time for speed + SEO
export async function generateStaticParams() {
  return getAllSlugs().map(slug => ({ slug }))
}

export async function generateMetadata({ params }: PageProps): Promise<Metadata> {
  const { slug } = await params
  const post = getPostBySlug(slug)
  if (!post) return { title: 'Post not found — Ominvo' }

  return {
    title: `${post.title} — Ominvo`,
    description: post.excerpt,
    openGraph: {
      title: post.title,
      description: post.excerpt,
      url: `https://ominvo.com/blog/${post.slug}`,
      type: 'article',
      publishedTime: post.date,
      tags: post.tags,
    },
    twitter: {
      card: 'summary_large_image',
      title: post.title,
      description: post.excerpt,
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

export default async function BlogPostPage({ params }: PageProps) {
  const { slug } = await params
  const post = getPostBySlug(slug)
  if (!post) notFound()

  const cat = CATEGORIES[post.category]
  const { prev, next } = getAdjacentPosts(slug)

  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      {/* Post header */}
      <article className="relative max-w-3xl mx-auto px-6 pt-12 md:pt-16 pb-20">
        {/* Back link */}
        <Link
          href="/blog"
          className="inline-flex items-center gap-1 text-xs text-gray-500 hover:text-[#F5B84B] transition-colors mb-8 group"
        >
          <span className="group-hover:-translate-x-0.5 transition-transform">←</span>
          <span>All posts</span>
        </Link>

        {/* Category + day badges */}
        <div className="flex items-center gap-2 mb-5">
          <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${cat.badgeClass}`}>
            {cat.label}
          </span>
          {post.day !== undefined && (
            <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-white/5 text-gray-400 border border-white/10">
              Day {post.day}
            </span>
          )}
        </div>

        {/* Title */}
        <h1
          className="font-serif text-3xl md:text-5xl font-bold leading-tight mb-6"
          style={{
            background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)',
            WebkitBackgroundClip: 'text',
            backgroundClip: 'text',
            color: 'transparent',
          }}
        >
          {post.title}
        </h1>

        {/* Meta row */}
        <div className="flex items-center gap-3 text-sm text-gray-500 mb-12 pb-6 border-b border-white/10">
          <span>{formatDate(post.date)}</span>
          <span className="w-1 h-1 rounded-full bg-gray-600"></span>
          <span>{post.readingTimeText}</span>
        </div>

        {/* MDX body */}
        <div className="blog-prose">
          <MDXRemote
            source={post.content}
            options={{ mdxOptions: { rehypePlugins: [rehypeHighlight] } }}
            components={{
              PriceCompareBar,
              PieChart,
              LineChart,
              CompareTable,
              StatCallout,
            }}
          />
        </div>

        {/* Tags */}
        {post.tags.length > 0 && (
          <div className="mt-16 pt-8 border-t border-white/10">
            <p className="text-xs text-gray-500 uppercase tracking-wide mb-3">Tagged</p>
            <div className="flex flex-wrap gap-2">
              {post.tags.map(tag => (
                <span
                  key={tag}
                  className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-white/5 text-gray-400 border border-white/10"
                >
                  #{tag}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Founder footer */}
        <div className="mt-12 pt-8 border-t border-white/10">
          <p className="text-xs text-gray-500 uppercase tracking-wide mb-2">Written by</p>
          <p className="text-sm text-white">The founder of Ominvo</p>
          <p className="text-xs text-gray-500 mt-1">
            Building review management for single-location small businesses.
            {' '}
            <Link href="/waitlist" className="text-[#F5B84B] hover:underline">
              Join the waitlist →
            </Link>
          </p>
        </div>

        {/* Prev / Next nav */}
        {(prev || next) && (
          <div className="mt-16 pt-8 border-t border-white/10 grid grid-cols-1 md:grid-cols-2 gap-4">
            {prev ? (
              <Link
                href={`/blog/${prev.slug}`}
                className="block p-5 bg-white/[0.02] border border-white/10 hover:border-[#F5B84B]/30 rounded-2xl transition-colors group"
              >
                <p className="text-xs text-gray-500 mb-2">← Newer post</p>
                <p className="text-sm text-white group-hover:text-[#F5B84B] transition-colors line-clamp-2">{prev.title}</p>
              </Link>
            ) : <div />}
            {next ? (
              <Link
                href={`/blog/${next.slug}`}
                className="block p-5 bg-white/[0.02] border border-white/10 hover:border-[#F5B84B]/30 rounded-2xl transition-colors group text-right"
              >
                <p className="text-xs text-gray-500 mb-2">Older post →</p>
                <p className="text-sm text-white group-hover:text-[#F5B84B] transition-colors line-clamp-2">{next.title}</p>
              </Link>
            ) : <div />}
          </div>
        )}
      </article>

      <SiteFooter />
    </div>
  )
}
