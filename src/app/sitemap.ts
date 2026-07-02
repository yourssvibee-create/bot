import type { MetadataRoute } from 'next'
import { getAllPostsMeta } from '@/lib/blog'
import { getAllArticlePaths } from '@/lib/help'
import { HELP_CATEGORIES, type HelpCategory } from '@/lib/help-types'
import { getAllResourcesMeta } from '@/lib/resources'
import { RESOURCE_CATEGORIES, type ResourceCategory } from '@/lib/resources-types'

const SITE_URL = 'https://ominvo.com'

export default function sitemap(): MetadataRoute.Sitemap {
  const now = new Date()

  // Static marketing pages — manually listed for explicit control over priority + frequency
  const staticPages: MetadataRoute.Sitemap = [
    {
      url: `${SITE_URL}/`,
      lastModified: now,
      changeFrequency: 'weekly',
      priority: 1.0,
    },
    {
      url: `${SITE_URL}/pricing`,
      lastModified: now,
      changeFrequency: 'weekly',
      priority: 0.9,
    },
    {
      url: `${SITE_URL}/how-it-works`,
      lastModified: now,
      changeFrequency: 'monthly',
      priority: 0.8,
    },
    {
      url: `${SITE_URL}/roi-calculator`,
      lastModified: now,
      changeFrequency: 'monthly',
      priority: 0.8,
    },
    {
      url: `${SITE_URL}/waitlist`,
      lastModified: now,
      changeFrequency: 'weekly',
      priority: 0.9,
    },
    {
      url: `${SITE_URL}/blog`,
      lastModified: now,
      changeFrequency: 'daily',
      priority: 0.8,
    },
    {
      url: `${SITE_URL}/changelog`,
      lastModified: now,
      changeFrequency: 'weekly',
      priority: 0.7,
    },
    {
      url: `${SITE_URL}/about`,
      lastModified: now,
      changeFrequency: 'monthly',
      priority: 0.5,
    },
    {
      url: `${SITE_URL}/security`,
      lastModified: now,
      changeFrequency: 'monthly',
      priority: 0.5,
    },
    {
      url: `${SITE_URL}/status`,
      lastModified: now,
      changeFrequency: 'daily',
      priority: 0.4,
    },
    {
      url: `${SITE_URL}/legal`,
      lastModified: now,
      changeFrequency: 'yearly',
      priority: 0.3,
    },
    {
      url: `${SITE_URL}/terms`,
      lastModified: now,
      changeFrequency: 'yearly',
      priority: 0.3,
    },
    {
      url: `${SITE_URL}/privacy`,
      lastModified: now,
      changeFrequency: 'yearly',
      priority: 0.3,
    },
    {
      url: `${SITE_URL}/acceptable-use`,
      lastModified: now,
      changeFrequency: 'yearly',
      priority: 0.3,
    },
    // Feature pages
    {
      url: `${SITE_URL}/features/instant-alerts`,
      lastModified: now,
      changeFrequency: 'monthly',
      priority: 0.8,
    },
    {
      url: `${SITE_URL}/features/ai-replies`,
      lastModified: now,
      changeFrequency: 'monthly',
      priority: 0.8,
    },
    {
      url: `${SITE_URL}/features/analytics-dashboard`,
      lastModified: now,
      changeFrequency: 'monthly',
      priority: 0.8,
    },
    {
      url: `${SITE_URL}/features/smart-filters`,
      lastModified: now,
      changeFrequency: 'monthly',
      priority: 0.8,
    },
    {
      url: `${SITE_URL}/features/alert-preferences`,
      lastModified: now,
      changeFrequency: 'monthly',
      priority: 0.8,
    },
    {
      url: `${SITE_URL}/why-us`,
      lastModified: now,
      changeFrequency: 'monthly',
      priority: 0.7,
    },
    // Competitor comparison pages
    {
      url: `${SITE_URL}/vs/birdeye`,
      lastModified: now,
      changeFrequency: 'monthly',
      priority: 0.7,
    },
    {
      url: `${SITE_URL}/vs/podium`,
      lastModified: now,
      changeFrequency: 'monthly',
      priority: 0.7,
    },
    {
      url: `${SITE_URL}/vs/grade.us`,
      lastModified: now,
      changeFrequency: 'monthly',
      priority: 0.7,
    },
    {
      url: `${SITE_URL}/vs/reviewtrackers`,
      lastModified: now,
      changeFrequency: 'monthly',
      priority: 0.7,
    },
    {
      url: `${SITE_URL}/faq`,
      lastModified: now,
      changeFrequency: 'monthly',
      priority: 0.7,
    },
    // Industry landing pages
    {
      url: `${SITE_URL}/industries/salons`,
      lastModified: now,
      changeFrequency: 'monthly',
      priority: 0.7,
    },
    {
      url: `${SITE_URL}/industries/restaurants`,
      lastModified: now,
      changeFrequency: 'monthly',
      priority: 0.7,
    },
    {
      url: `${SITE_URL}/industries/gyms`,
      lastModified: now,
      changeFrequency: 'monthly',
      priority: 0.7,
    },
    {
      url: `${SITE_URL}/industries/dental`,
      lastModified: now,
      changeFrequency: 'monthly',
      priority: 0.7,
    },
    {
      url: `${SITE_URL}/industries/med-spas`,
      lastModified: now,
      changeFrequency: 'monthly',
      priority: 0.7,
    },
    {
      url: `${SITE_URL}/industries/auto-services`,
      lastModified: now,
      changeFrequency: 'monthly',
      priority: 0.7,
    },
    {
      url: `${SITE_URL}/industries/home-services`,
      lastModified: now,
      changeFrequency: 'monthly',
      priority: 0.7,
    },
  ]

  // Dynamic blog post URLs from the markdown files in content/blog/
  const blogPosts: MetadataRoute.Sitemap = getAllPostsMeta().map(post => ({
    url: `${SITE_URL}/blog/${post.slug}`,
    lastModified: new Date(post.date),
    changeFrequency: 'monthly' as const,
    priority: 0.6,
  }))

  // Help center static entries
  const helpStatic: MetadataRoute.Sitemap = [
    {
      url: `${SITE_URL}/help`,
      lastModified: now,
      changeFrequency: 'weekly' as const,
      priority: 0.7,
    },
    ...(Object.keys(HELP_CATEGORIES) as HelpCategory[]).map(cat => ({
      url: `${SITE_URL}/help/${cat}`,
      lastModified: now,
      changeFrequency: 'monthly' as const,
      priority: 0.6,
    })),
  ]

  // Dynamic help article URLs from MDX files in content/help/
  const helpArticles: MetadataRoute.Sitemap = getAllArticlePaths().map(({ category, slug }) => ({
    url: `${SITE_URL}/help/${category}/${slug}`,
    lastModified: now,
    changeFrequency: 'monthly' as const,
    priority: 0.5,
  }))

  // Resources static entries
  const resourcesStatic: MetadataRoute.Sitemap = [
    {
      url: `${SITE_URL}/resources`,
      lastModified: now,
      changeFrequency: 'weekly' as const,
      priority: 0.7,
    },
    ...(Object.keys(RESOURCE_CATEGORIES) as ResourceCategory[]).map(cat => ({
      url: `${SITE_URL}/resources/category/${cat}`,
      lastModified: now,
      changeFrequency: 'monthly' as const,
      priority: 0.6,
    })),
  ]

  // Dynamic resource article URLs from MDX files in content/resources/
  const resourceArticles: MetadataRoute.Sitemap = getAllResourcesMeta().map(article => ({
    url: `${SITE_URL}/resources/${article.slug}`,
    lastModified: now,
    changeFrequency: 'monthly' as const,
    priority: 0.5,
  }))

  return [...staticPages, ...blogPosts, ...helpStatic, ...helpArticles, ...resourcesStatic, ...resourceArticles]
}
