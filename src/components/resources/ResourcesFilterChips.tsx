'use client'

import { useState } from 'react'
import Link from 'next/link'
import { RESOURCE_CATEGORIES, type ResourceCategory, type ResourceArticleMeta } from '@/lib/resources-types'

type FilterValue = 'all' | ResourceCategory

const CATEGORY_ORDER = Object.keys(RESOURCE_CATEGORIES) as ResourceCategory[]

type Props = {
  articles: ResourceArticleMeta[]
}

export function ResourcesFilterChips({ articles }: Props) {
  const [filter, setFilter] = useState<FilterValue>('all')

  const filtered = filter === 'all' ? articles : articles.filter(a => a.category === filter)

  const counts: Record<FilterValue, number> = {
    all: articles.length,
    'the-basics': articles.filter(a => a.category === 'the-basics').length,
    'damage-control': articles.filter(a => a.category === 'damage-control').length,
    'the-numbers': articles.filter(a => a.category === 'the-numbers').length,
  }

  return (
    <div>
      {/* Chip row */}
      <div className="flex flex-wrap gap-2 mb-8" role="tablist" aria-label="Filter articles by category">
        <FilterChip
          label="All"
          count={counts.all}
          active={filter === 'all'}
          onClick={() => setFilter('all')}
        />
        {CATEGORY_ORDER.map(cat => (
          <FilterChip
            key={cat}
            label={RESOURCE_CATEGORIES[cat].label}
            count={counts[cat]}
            active={filter === cat}
            onClick={() => setFilter(cat)}
          />
        ))}
      </div>

      {/* Filtered grid — same structure/classNames as the prior static "More articles" grid */}
      {filtered.length === 0 ? (
        <p className="text-gray-500 text-sm">No articles in this category yet.</p>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
          {filtered.map(article => {
            const cat = RESOURCE_CATEGORIES[article.category]
            return (
              <Link
                key={`${article.category}/${article.slug}`}
                href={`/resources/${article.slug}`}
                className="block p-6 rounded-2xl bg-white/[0.03] border border-white/10 hover:border-[#F5B84B]/30 transition-colors group"
              >
                <div className="flex items-center gap-2 mb-3">
                  <span className="inline-block text-[10px] uppercase tracking-wide text-[#F5B84B] bg-[#F5B84B]/10 border border-[#F5B84B]/20 px-2 py-0.5 rounded-full">
                    {cat.label}
                  </span>
                  <span className="w-1 h-1 rounded-full bg-gray-600"></span>
                  <span className="text-[10px] text-gray-500 uppercase tracking-wide">
                    {article.readingTimeText}
                  </span>
                </div>
                <p className="text-sm font-medium text-white group-hover:text-[#F5B84B] transition-colors">
                  {article.title}
                </p>
                <p className="text-xs text-gray-500 leading-relaxed mt-2 line-clamp-2">
                  {article.excerpt}
                </p>
              </Link>
            )
          })}
        </div>
      )}
    </div>
  )
}

type FilterChipProps = {
  label: string
  count: number
  active: boolean
  onClick: () => void
}

function FilterChip({ label, count, active, onClick }: FilterChipProps) {
  const base = 'inline-flex items-center gap-1.5 text-[11px] uppercase tracking-wide px-3 py-1 rounded-full border transition-colors cursor-pointer'
  const activeCls = 'bg-[#F5B84B] text-[#0A0A0A] border-[#F5B84B]'
  const inactiveCls = 'text-[#F5B84B] bg-[#F5B84B]/10 border-[#F5B84B]/20 hover:bg-[#F5B84B]/20 hover:border-[#F5B84B]/40'

  return (
    <button
      type="button"
      role="tab"
      aria-selected={active}
      onClick={onClick}
      className={`${base} ${active ? activeCls : inactiveCls}`}
    >
      <span>{label}</span>
      <span className={active ? 'text-[#0A0A0A]/70' : 'text-[#F5B84B]/60'}>{count}</span>
    </button>
  )
}
