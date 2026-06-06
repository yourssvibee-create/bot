import Link from 'next/link'
import { CATEGORIES, type BlogPostMeta } from '@/lib/blog-types'

function formatDate(iso: string): string {
  return new Date(iso).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  })
}

export function PostCard({ post }: { post: BlogPostMeta }) {
  const cat = CATEGORIES[post.category]

  return (
    <Link
      href={`/blog/${post.slug}`}
      className="group block bg-white/[0.03] hover:bg-white/[0.05] border border-white/10 hover:border-[#F5B84B]/30 rounded-2xl p-6 transition-all duration-200"
    >
      {/* Category + day badge row */}
      <div className="flex items-center gap-2 mb-4">
        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${cat.badgeClass}`}>
          {cat.label}
        </span>
        {post.day !== undefined && (
          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-white/5 text-gray-400 border border-white/10">
            Day {post.day}
          </span>
        )}
      </div>

      {/* Title */}
      <h2 className="font-serif text-xl md:text-2xl font-bold leading-snug mb-3 text-white group-hover:text-[#F5B84B] transition-colors">
        {post.title}
      </h2>

      {/* Excerpt */}
      <p className="text-gray-400 text-sm leading-relaxed mb-4 line-clamp-3">
        {post.excerpt}
      </p>

      {/* Footer meta */}
      <div className="flex items-center gap-3 text-xs text-gray-500">
        <span>{formatDate(post.date)}</span>
        <span className="w-1 h-1 rounded-full bg-gray-600"></span>
        <span>{post.readingTimeText}</span>
      </div>
    </Link>
  )
}
