'use client'

import { useState } from 'react'
import { CATEGORIES, type BlogCategory, type BlogPostMeta } from '@/lib/blog-types'
import { PostCard } from '@/components/blog/PostCard'

type FilterValue = 'all' | BlogCategory

const FILTER_ORDER: FilterValue[] = ['all', 'building', 'field-notes', 'playbooks', 'stories', 'updates']

export function BlogIndexClient({ posts }: { posts: BlogPostMeta[] }) {
  const [filter, setFilter] = useState<FilterValue>('all')

  const filtered = filter === 'all' ? posts : posts.filter(p => p.category === filter)

  return (
    <>
      {/* Filter chips */}
      <div className="flex flex-wrap gap-2 mb-10">
        {FILTER_ORDER.map(f => {
          const isActive = filter === f
          const label = f === 'all' ? 'All' : CATEGORIES[f].label
          return (
            <button
              key={f}
              onClick={() => setFilter(f)}
              className={`px-4 py-1.5 text-sm rounded-full border transition-all duration-150 cursor-pointer ${
                isActive
                  ? 'bg-[#F5B84B] text-black border-[#F5B84B] font-medium'
                  : 'bg-white/5 text-gray-300 border-white/10 hover:bg-white/10 hover:border-white/20'
              }`}
            >
              {label}
            </button>
          )
        })}
      </div>

      {/* Post grid */}
      {filtered.length === 0 ? (
        <div className="text-center py-20 bg-white/[0.02] border border-white/5 rounded-2xl">
          <p className="text-gray-400 text-sm">No posts in this category yet.</p>
          <p className="text-gray-600 text-xs mt-2">Check back soon — new posts publish almost daily.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {filtered.map(post => (
            <PostCard key={post.slug} post={post} />
          ))}
        </div>
      )}

      {/* Result count footer */}
      {filtered.length > 0 && (
        <p className="text-center text-xs text-gray-600 mt-10">
          Showing {filtered.length} {filtered.length === 1 ? 'post' : 'posts'}
          {filter !== 'all' && ` in ${CATEGORIES[filter].label}`}
        </p>
      )}
    </>
  )
}
