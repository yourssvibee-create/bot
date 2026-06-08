import fs from 'fs'
import path from 'path'
import matter from 'gray-matter'
import readingTime from 'reading-time'
import { HELP_CATEGORIES, type HelpCategory, type HelpArticleMeta } from './help-types'

// ============================================================
// Types
// ============================================================

export type HelpArticle = HelpArticleMeta & {
  content: string
}

// ============================================================
// File system helpers
// ============================================================

const HELP_DIR = path.join(process.cwd(), 'content', 'help')

function helpDirExists(): boolean {
  try {
    return fs.existsSync(HELP_DIR) && fs.statSync(HELP_DIR).isDirectory()
  } catch {
    return false
  }
}

function isValidCategory(c: unknown): c is HelpCategory {
  return typeof c === 'string' && c in HELP_CATEGORIES
}

function slugFromFilename(filename: string): string {
  return filename.replace(/\.(md|mdx)$/, '')
}

function parseArticleFile(categorySlug: HelpCategory, filename: string): HelpArticle | null {
  try {
    const fullPath = path.join(HELP_DIR, categorySlug, filename)
    const raw = fs.readFileSync(fullPath, 'utf-8')
    const { data, content } = matter(raw)

    if (!data.title || typeof data.title !== 'string') {
      console.warn(`[help] Missing title in ${categorySlug}/${filename}`)
      return null
    }
    if (!data.excerpt || typeof data.excerpt !== 'string') {
      console.warn(`[help] Missing excerpt in ${categorySlug}/${filename}`)
      return null
    }
    if (!data.lastUpdated || isNaN(new Date(String(data.lastUpdated)).getTime())) {
      console.warn(`[help] Missing or invalid lastUpdated in ${categorySlug}/${filename}`)
      return null
    }

    const rt = readingTime(content)

    return {
      slug: slugFromFilename(filename),
      category: categorySlug,
      title: String(data.title),
      excerpt: String(data.excerpt),
      lastUpdated: String(data.lastUpdated),
      readingTimeMinutes: Math.ceil(rt.minutes),
      readingTimeText: rt.text,
      featured: data.featured === true,
      order: typeof data.order === 'number' ? data.order : 999,
      content,
    }
  } catch (err) {
    console.error(`[help] Failed to parse ${categorySlug}/${filename}:`, err)
    return null
  }
}

function readCategoryFiles(categorySlug: HelpCategory): HelpArticle[] {
  if (!helpDirExists()) return []
  const catDir = path.join(HELP_DIR, categorySlug)
  try {
    if (!fs.existsSync(catDir) || !fs.statSync(catDir).isDirectory()) return []
    return fs.readdirSync(catDir)
      .filter(f => f.endsWith('.md') || f.endsWith('.mdx'))
      .map(f => parseArticleFile(categorySlug, f))
      .filter((a): a is HelpArticle => a !== null)
      .sort((a, b) => (a.order ?? 999) - (b.order ?? 999))
  } catch {
    return []
  }
}

// ============================================================
// Public API
// ============================================================

/**
 * Returns all articles across all categories, sorted by category then order.
 */
export function getAllArticlesMeta(): HelpArticleMeta[] {
  if (!helpDirExists()) return []
  return (Object.keys(HELP_CATEGORIES) as HelpCategory[]).flatMap(cat =>
    readCategoryFiles(cat).map(({ content: _content, ...meta }) => meta)
  )
}

/**
 * Returns articles for a single category, sorted by order asc.
 */
export function getArticlesByCategory(category: HelpCategory): HelpArticleMeta[] {
  if (!isValidCategory(category)) return []
  return readCategoryFiles(category).map(({ content: _content, ...meta }) => meta)
}

/**
 * Returns a single article by category + slug, including MDX content body.
 * Returns null if not found or category is invalid.
 */
export function getArticleBySlug(category: string, slug: string): HelpArticle | null {
  if (!isValidCategory(category)) return null
  if (!helpDirExists()) return null
  const catDir = path.join(HELP_DIR, category)
  if (!fs.existsSync(catDir)) return null
  const files = fs.readdirSync(catDir).filter(f => f.endsWith('.md') || f.endsWith('.mdx'))
  const filename = files.find(f => slugFromFilename(f) === slug)
  if (!filename) return null
  return parseArticleFile(category, filename)
}

/**
 * Returns all { category, slug } pairs — used by generateStaticParams() for /help/[category]/[slug].
 */
export function getAllArticlePaths(): { category: string; slug: string }[] {
  if (!helpDirExists()) return []
  return (Object.keys(HELP_CATEGORIES) as HelpCategory[]).flatMap(cat => {
    const catDir = path.join(HELP_DIR, cat)
    try {
      if (!fs.existsSync(catDir) || !fs.statSync(catDir).isDirectory()) return []
      return fs.readdirSync(catDir)
        .filter(f => f.endsWith('.md') || f.endsWith('.mdx'))
        .map(f => ({ category: cat, slug: slugFromFilename(f) }))
    } catch {
      return []
    }
  })
}

/**
 * Returns the prev and next articles within the same category (by order).
 */
export function getAdjacentArticles(category: HelpCategory, slug: string): {
  prev: HelpArticleMeta | null
  next: HelpArticleMeta | null
} {
  const articles = getArticlesByCategory(category)
  const idx = articles.findIndex(a => a.slug === slug)
  if (idx === -1) return { prev: null, next: null }
  return {
    prev: idx > 0 ? articles[idx - 1] : null,
    next: idx < articles.length - 1 ? articles[idx + 1] : null,
  }
}

/**
 * Returns articles where featured=true, sorted by order asc.
 */
export function getFeaturedArticles(): HelpArticleMeta[] {
  return getAllArticlesMeta()
    .filter(a => a.featured)
    .sort((a, b) => (a.order ?? 999) - (b.order ?? 999))
}

export { HELP_CATEGORIES, type HelpCategory, type HelpArticleMeta }
