// Pure types + category metadata. Safe to import from client components.
// No Node.js APIs here — see blog.ts for the file-system loader.

export type BlogCategory = 'building' | 'field-notes' | 'playbooks' | 'stories' | 'updates'

export type BlogPostMeta = {
  slug: string
  title: string
  date: string
  category: BlogCategory
  excerpt: string
  tags: string[]
  day?: number
  readingTimeMinutes: number
  readingTimeText: string
}

export const CATEGORIES: Record<BlogCategory, {
  label: string
  slug: BlogCategory
  description: string
  badgeClass: string
}> = {
  building: {
    label: 'Building Ominvo',
    slug: 'building',
    description: 'The daily journal — what shipped, what broke, what I decided and why.',
    badgeClass: 'bg-[#F5B84B]/15 text-[#F5B84B] border-[#F5B84B]/30',
  },
  'field-notes': {
    label: 'Field Notes',
    slug: 'field-notes',
    description: 'Industry-specific insights about salons, restaurants, gyms, dental, and beyond.',
    badgeClass: 'bg-white/10 text-white border-white/20',
  },
  playbooks: {
    label: 'Playbooks',
    slug: 'playbooks',
    description: 'Tactical guides for small business owners — short, specific, immediately useful.',
    badgeClass: 'bg-[#F5B84B]/8 text-[#F5B84B]/90 border-[#F5B84B]/20',
  },
  stories: {
    label: 'Customer Stories',
    slug: 'stories',
    description: 'How real businesses turned reviews into reputation.',
    badgeClass: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30',
  },
  updates: {
    label: 'Product Updates',
    slug: 'updates',
    description: 'Major feature launches and product news.',
    badgeClass: 'bg-blue-500/15 text-blue-300 border-blue-500/30',
  },
}
