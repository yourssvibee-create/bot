import type { MetadataRoute } from 'next'

const DISALLOW_PATHS = [
  '/api/',
  '/admin',
  '/dashboard',
  '/settings',
  '/onboarding',
  '/login',
  '/signup',
  '/forgot-password',
  '/reset-password',
]

const AI_BOTS = [
  'GPTBot',
  'OAI-SearchBot',
  'ChatGPT-User',
  'ClaudeBot',
  'Claude-Web',
  'PerplexityBot',
  'Perplexity-User',
  'Google-Extended',
  'CCBot',
]

export default function robots(): MetadataRoute.Robots {
  return {
    rules: [
      {
        userAgent: '*',
        allow: '/',
        disallow: DISALLOW_PATHS,
      },
      ...AI_BOTS.map(userAgent => ({
        userAgent,
        allow: '/',
        disallow: DISALLOW_PATHS,
      })),
    ],
    sitemap: 'https://ominvo.com/sitemap.xml',
  }
}
