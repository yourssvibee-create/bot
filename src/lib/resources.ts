import fs from 'fs'
import path from 'path'
import matter from 'gray-matter'
import readingTime from 'reading-time'
import { RESOURCE_CATEGORIES, type ResourceCategory, type ResourceArticleMeta } from './resources-types'

// ============================================================
// Types
// ============================================================

export type ResourceArticle = ResourceArticleMeta & {
  content: string
}

// ============================================================
// File system helpers
// ============================================================

const RESOURCES_DIR = path.join(process.cwd(), 'content', 'resources')

function resourcesDirExists(): boolean {
  try {
    return fs.existsSync(RESOURCES_DIR) && fs.statSync(RESOURCES_DIR).isDirectory()
  } catch {
    return false
  }
}

function isValidCategory(c: unknown): c is ResourceCategory {
  return typeof c === 'string' && c in RESOURCE_CATEGORIES
}

function slugFromFilename(filename: string): string {
  return filename.replace(/\.(md|mdx)$/, '')
}

function parseResourceFile(categorySlug: ResourceCategory, filename: string): ResourceArticle | null {
  try {
    const fullPath = path.join(RESOURCES_DIR, categorySlug, filename)
    const raw = fs.readFileSync(fullPath, 'utf-8')
    const { data, content } = matter(raw)

    if (!data.title || typeof data.title !== 'string') {
      console.warn(`[resources] Missing title in ${categorySlug}/${filename}`)
      return null
    }
    if (!data.excerpt || typeof data.excerpt !== 'string') {
      console.warn(`[resources] Missing excerpt in ${categorySlug}/${filename}`)
      return null
    }
    if (!data.lastUpdated || isNaN(new Date(String(data.lastUpdated)).getTime())) {
      console.warn(`[resources] Missing or invalid lastUpdated in ${categorySlug}/${filename}`)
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
    console.error(`[resources] Failed to parse ${categorySlug}/${filename}:`, err)
    return null
  }
}

function readCategoryFiles(categorySlug: ResourceCategory): ResourceArticle[] {
  if (!resourcesDirExists()) return []
  const catDir = path.join(RESOURCES_DIR, categorySlug)
  try {
    if (!fs.existsSync(catDir) || !fs.statSync(catDir).isDirectory()) return []
    return fs.readdirSync(catDir)
      .filter(f => f.endsWith('.md') || f.endsWith('.mdx'))
      .map(f => parseResourceFile(categorySlug, f))
      .filter((a): a is ResourceArticle => a !== null)
      .sort((a, b) => (a.order ?? 999) - (b.order ?? 999))
  } catch {
    return []
  }
}

// ============================================================
// Public API
// ============================================================

/**
 * Returns all resource articles across all categories, sorted by category then order.
 */
export function getAllResourcesMeta(): ResourceArticleMeta[] {
  if (!resourcesDirExists()) return []
  return (Object.keys(RESOURCE_CATEGORIES) as ResourceCategory[]).flatMap(cat =>
    readCategoryFiles(cat).map(({ content: _content, ...meta }) => meta)
  )
}

/**
 * Returns a single resource article by slug (searches all categories), including MDX content body.
 * Returns null if not found.
 */
export function getResourceBySlug(slug: string): ResourceArticle | null {
  if (!resourcesDirExists()) return null
  for (const cat of Object.keys(RESOURCE_CATEGORIES) as ResourceCategory[]) {
    const catDir = path.join(RESOURCES_DIR, cat)
    if (!fs.existsSync(catDir)) continue
    const files = fs.readdirSync(catDir).filter(f => f.endsWith('.md') || f.endsWith('.mdx'))
    const filename = files.find(f => slugFromFilename(f) === slug)
    if (filename) return parseResourceFile(cat, filename)
  }
  return null
}

/**
 * Returns articles for a single category, sorted by order asc.
 */
export function getResourcesByCategory(category: ResourceCategory): ResourceArticleMeta[] {
  if (!isValidCategory(category)) return []
  return readCategoryFiles(category).map(({ content: _content, ...meta }) => meta)
}

/**
 * Returns articles where featured=true, sorted by order asc.
 */
export function getFeaturedResources(): ResourceArticleMeta[] {
  return getAllResourcesMeta()
    .filter(a => a.featured)
    .sort((a, b) => (a.order ?? 999) - (b.order ?? 999))
}

/**
 * Returns articles where featured is not true, sorted by order asc. Feeds the "More articles" slot.
 */
export function getMoreResources(): ResourceArticleMeta[] {
  return getAllResourcesMeta()
    .filter(a => !a.featured)
    .sort((a, b) => (a.order ?? 999) - (b.order ?? 999))
}

export { RESOURCE_CATEGORIES, type ResourceCategory, type ResourceArticleMeta }
