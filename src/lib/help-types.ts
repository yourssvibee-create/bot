// Pure types + category metadata. Safe to import from client components.
export type HelpCategory =
  | 'getting-started'
  | 'billing'
  | 'reviews-and-replies'
  | 'integrations'
  | 'account-and-security'

export type HelpArticleMeta = {
  slug: string             // article slug (no category prefix)
  category: HelpCategory
  title: string
  excerpt: string          // 1-sentence summary for category list + meta description
  lastUpdated: string      // ISO date string
  readingTimeMinutes: number
  readingTimeText: string
  featured?: boolean       // for landing page surfacing (Day 36 will use this)
  order?: number           // sort order within category, lower = first
}

export const HELP_CATEGORIES: Record<HelpCategory, {
  label: string
  slug: HelpCategory
  description: string
  icon: string             // tabler icon name (will render via lucide-react in components)
}> = {
  'getting-started': {
    label: 'Getting started',
    slug: 'getting-started',
    description: 'New to Ominvo — what it does, how it works, and how to set up your account.',
    icon: 'rocket',
  },
  billing: {
    label: 'Billing & subscriptions',
    slug: 'billing',
    description: 'Plan differences, upgrades, cancellation, refunds, and invoices.',
    icon: 'credit-card',
  },
  'reviews-and-replies': {
    label: 'Reviews & replies',
    slug: 'reviews-and-replies',
    description: 'How AI replies work, editing them, posting workflow, and tone control.',
    icon: 'message-square',
  },
  integrations: {
    label: 'Integrations',
    slug: 'integrations',
    description: 'Google Business Profile, future Meta integration, webhooks, and the API.',
    icon: 'plug',
  },
  'account-and-security': {
    label: 'Account & security',
    slug: 'account-and-security',
    description: 'Passwords, two-factor authentication, data deletion, and privacy.',
    icon: 'shield',
  },
}
