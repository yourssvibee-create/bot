import type { Metadata } from 'next'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import SunEffect from '@/components/home/SunEffect'
import { getAllPostsMeta } from '@/lib/blog'
import { BlogIndexClient } from './BlogIndexClient'

export const metadata: Metadata = {
  title: 'Blog — Ominvo',
  description:
    'Building Ominvo in public — daily notes, industry insights, and playbooks for small businesses managing their online reviews.',
  openGraph: {
    title: 'Ominvo Blog',
    description:
      'Daily founder notes, field research from the small business review trenches, and tactical playbooks.',
    url: 'https://ominvo.com/blog',
    type: 'website',
  },
}

export default function BlogIndexPage() {
  const posts = getAllPostsMeta()

  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white overflow-hidden">
      <SiteHeader />

      {/* Hero with SunEffect rays */}
      <section className="relative pt-16 pb-12 md:pt-24 md:pb-16">
        <SunEffect />
        <div className="relative z-10 max-w-3xl mx-auto px-6 text-center">
          <h1
            className="font-serif text-4xl md:text-5xl font-bold leading-tight mb-4"
            style={{
              background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)',
              WebkitBackgroundClip: 'text',
              backgroundClip: 'text',
              color: 'transparent',
            }}
          >
            Notes from the build.
          </h1>
          <p className="text-gray-400 text-base md:text-lg leading-relaxed max-w-2xl mx-auto">
            Founder notes from building Ominvo, field research from the small business review trenches,
            and tactical playbooks for owners who want better reviews without spending their evenings on Google.
          </p>
        </div>
      </section>

      {/* Post grid */}
      <section className="relative pb-24">
        <div className="max-w-5xl mx-auto px-6">
          <BlogIndexClient posts={posts} />
        </div>
      </section>

      <SiteFooter />
    </div>
  )
}
