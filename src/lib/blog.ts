import fs from 'fs'
import path from 'path'
import matter from 'gray-matter'
import readingTime from 'reading-time'
import { CATEGORIES, type BlogCategory, type BlogPostMeta } from './blog-types'

// ============================================================
// Types
// ============================================================

export type BlogPost = BlogPostMeta & {
  content: string // raw MDX/markdown body
}

// ============================================================
// File system helpers
// ============================================================

const BLOG_DIR = path.join(process.cwd(), 'content', 'blog')

function blogDirExists(): boolean {
  try {
    return fs.existsSync(BLOG_DIR) && fs.statSync(BLOG_DIR).isDirectory()
  } catch {
    return false
  }
}

function readAllPostFiles(): string[] {
  if (!blogDirExists()) return []
  return fs
    .readdirSync(BLOG_DIR)
    .filter(f => f.endsWith('.md') || f.endsWith('.mdx'))
}

function slugFromFilename(filename: string): string {
  return filename.replace(/\.(md|mdx)$/, '')
}

function parsePostFile(filename: string): BlogPost | null {
  try {
    const fullPath = path.join(BLOG_DIR, filename)
    const raw = fs.readFileSync(fullPath, 'utf-8')
    const { data, content } = matter(raw)

    // Normalize optional fields before validation — description is an accepted alias for excerpt
    const excerpt = data.excerpt ?? data.description ?? ''
    const category: BlogCategory = isValidCategory(data.category) ? data.category : 'building'

    // title and date are strictly required
    if (!data.title || !data.date || !excerpt) {
      console.warn(`[blog] Missing required frontmatter (title/date/excerpt) in ${filename}`)
      return null
    }

    const rt = readingTime(content)

    return {
      slug: slugFromFilename(filename),
      title: String(data.title),
      date: String(data.date),
      category,
      excerpt: String(excerpt),
      tags: Array.isArray(data.tags) ? data.tags.map(String) : [],
      day: typeof data.day === 'number' ? data.day : undefined,
      readingTimeMinutes: Math.ceil(rt.minutes),
      readingTimeText: rt.text,
      content,
    }
  } catch (err) {
    console.error(`[blog] Failed to parse ${filename}:`, err)
    return null
  }
}

function isValidCategory(c: unknown): c is BlogCategory {
  return typeof c === 'string' && c in CATEGORIES
}

// ============================================================
// Public API — used by /blog and /blog/[slug] pages
// ============================================================

/**
 * Returns all posts, sorted newest first. Metadata only (no content body).
 */
export function getAllPostsMeta(): BlogPostMeta[] {
  const files = readAllPostFiles()
  const posts = files
    .map(parsePostFile)
    .filter((p): p is BlogPost => p !== null)
    .sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime())

  // Strip content body for index pages — saves memory + transfer
  return posts.map(({ content: _content, ...meta }) => meta)
}

/**
 * Returns posts filtered by category, newest first.
 */
export function getPostsByCategory(category: BlogCategory): BlogPostMeta[] {
  return getAllPostsMeta().filter(p => p.category === category)
}

/**
 * Returns a single post by slug, including content body for rendering.
 * Returns null if not found.
 */
export function getPostBySlug(slug: string): BlogPost | null {
  const files = readAllPostFiles()
  const filename = files.find(f => slugFromFilename(f) === slug)
  if (!filename) return null
  return parsePostFile(filename)
}

/**
 * Returns all valid slugs — used by generateStaticParams() for /blog/[slug].
 */
export function getAllSlugs(): string[] {
  return readAllPostFiles().map(slugFromFilename)
}

/**
 * Returns the next and previous posts (by date) relative to a given slug.
 * Useful for prev/next navigation on /blog/[slug].
 */
export function getAdjacentPosts(slug: string): {
  prev: BlogPostMeta | null
  next: BlogPostMeta | null
} {
  const allPosts = getAllPostsMeta()
  const currentIndex = allPosts.findIndex(p => p.slug === slug)
  if (currentIndex === -1) return { prev: null, next: null }

  // Posts sorted newest-first, so prev = newer (lower index), next = older (higher index)
  return {
    prev: currentIndex > 0 ? allPosts[currentIndex - 1] : null,
    next: currentIndex < allPosts.length - 1 ? allPosts[currentIndex + 1] : null,
  }
}

export { CATEGORIES, type BlogCategory, type BlogPostMeta }
