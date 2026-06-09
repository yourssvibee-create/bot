'use client'

import { useState } from 'react'
import Link from 'next/link'
import { ThumbsUp, ThumbsDown } from 'lucide-react'
import { usePathname } from 'next/navigation'
import type { HelpCategory } from '@/lib/help-types'

type AdjacentArticle = {
  title: string
  slug: string
  category: HelpCategory
}

type Props = {
  prev: AdjacentArticle | null
  next: AdjacentArticle | null
  lastUpdated: string
}

function formatDate(iso: string): string {
  return new Date(iso).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  })
}

export default function ArticleFooter({ prev, next, lastUpdated }: Props) {
  const [feedback, setFeedback] = useState<'thanks-yes' | 'thanks-no' | null>(null)
  const pathname = usePathname()
  const slug = pathname.split('/').pop() || ''
  const category = pathname.split('/')[2] || ''

  function handleFeedback(response: 'yes' | 'no') {
    setFeedback(response === 'yes' ? 'thanks-yes' : 'thanks-no')
    try {
      fetch('/api/help/feedback', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ article_slug: slug, category, helpful: response === 'yes' }),
      }).catch(() => {})
    } catch {
      // feedback failure must not break the page
    }
  }

  return (
    <div className="mt-12">
      {/* Was this helpful? */}
      <div className="border-t border-white/10 py-8">
        <p className="text-sm font-medium text-white mb-4">Was this helpful?</p>
        {feedback ? (
          <p className="text-sm text-gray-400">Thanks for the feedback.</p>
        ) : (
          <div className="flex items-center gap-3">
            <button
              onClick={() => handleFeedback('yes')}
              className="flex items-center gap-2 px-4 py-2 text-sm text-gray-300 border border-white/15 rounded-lg hover:border-[#F5B84B] hover:text-[#F5B84B] transition-colors"
            >
              <ThumbsUp size={14} />
              Yes
            </button>
            <button
              onClick={() => handleFeedback('no')}
              className="flex items-center gap-2 px-4 py-2 text-sm text-gray-300 border border-white/15 rounded-lg hover:border-[#F5B84B] hover:text-[#F5B84B] transition-colors"
            >
              <ThumbsDown size={14} />
              No
            </button>
          </div>
        )}
      </div>

      {/* Last updated */}
      <p className="text-xs text-gray-500 mb-8">
        Last updated: {formatDate(lastUpdated)}
      </p>

      {/* Prev / Next nav */}
      <div className="border-t border-white/10 pt-8 mt-8 grid grid-cols-1 md:grid-cols-2 gap-4">
        {prev ? (
          <Link
            href={`/help/${prev.category}/${prev.slug}`}
            className="block p-5 bg-white/[0.02] border border-white/10 hover:border-[#F5B84B]/30 rounded-2xl transition-colors group"
          >
            <p className="text-xs uppercase tracking-wide text-gray-500 mb-2">← Previous</p>
            <p className="text-sm font-medium text-white group-hover:text-[#F5B84B] transition-colors line-clamp-2">
              {prev.title}
            </p>
          </Link>
        ) : <div />}
        {next ? (
          <Link
            href={`/help/${next.category}/${next.slug}`}
            className="block p-5 bg-white/[0.02] border border-white/10 hover:border-[#F5B84B]/30 rounded-2xl transition-colors group text-right"
          >
            <p className="text-xs uppercase tracking-wide text-gray-500 mb-2">Next →</p>
            <p className="text-sm font-medium text-white group-hover:text-[#F5B84B] transition-colors line-clamp-2">
              {next.title}
            </p>
          </Link>
        ) : <div />}
      </div>
    </div>
  )
}
