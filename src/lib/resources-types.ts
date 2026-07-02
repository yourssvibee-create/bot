// Pure types + category metadata. Safe to import from client components.
export type ResourceCategory =
  | 'the-basics'
  | 'damage-control'
  | 'the-numbers'

export type ResourceArticleMeta = {
  slug: string             // article slug (no category prefix)
  category: ResourceCategory
  title: string
  excerpt: string          // 1-sentence summary for category list + meta description
  lastUpdated: string      // ISO date string
  readingTimeMinutes: number
  readingTimeText: string
  featured?: boolean       // for landing page surfacing
  order?: number           // sort order within category, lower = first
}

export const RESOURCE_CATEGORIES: Record<ResourceCategory, {
  label: string
  slug: ResourceCategory
  description: string
  icon: string             // lucide-react icon name (PascalCase, rendered directly by component name)
}> = {
  'the-basics': {
    label: 'The basics',
    slug: 'the-basics',
    description: 'Foundational questions every business with a Google profile eventually asks.',
    icon: 'Lightbulb',
  },
  'damage-control': {
    label: 'Damage control',
    slug: 'damage-control',
    description: 'Fake reviews, 1-star responses, removal policy — the hard cases.',
    icon: 'ShieldAlert',
  },
  'the-numbers': {
    label: 'The numbers',
    slug: 'the-numbers',
    description: 'Rating math, revenue impact, industry benchmarks — the data behind reputation.',
    icon: 'TrendingUp',
  },
}
