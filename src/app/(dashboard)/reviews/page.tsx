'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import Image from 'next/image'
import { Inbox, Lock, Loader2, Check } from 'lucide-react'

type FilterType = 'all' | 'needs-reply' | 'replied'

interface Review {
  id: number
  name: string
  rating: number
  text: string
  date: string
  replied: boolean
}

const REVIEWS: Review[] = [
  {
    id: 1,
    name: 'Sarah Mitchell',
    rating: 5,
    text: 'Absolutely love this place! The staff is incredibly warm and the results were amazing. Will definitely be coming back.',
    date: '2 days ago',
    replied: true,
  },
  {
    id: 2,
    name: 'James Kowalski',
    rating: 2,
    text: 'Waited 45 minutes past my appointment. The service itself was okay but the time management needs serious work.',
    date: '3 days ago',
    replied: false,
  },
  {
    id: 3,
    name: 'Emily Carter',
    rating: 5,
    text: "Best salon experience I've had. Clean, professional, and the team really listens to what you want.",
    date: '5 days ago',
    replied: true,
  },
  {
    id: 4,
    name: 'Tom Nguyen',
    rating: 4,
    text: 'Good experience overall. The ambiance is great and staff is friendly. Pricing is a bit on the higher side.',
    date: '1 week ago',
    replied: false,
  },
  {
    id: 5,
    name: 'Rachel Burns',
    rating: 1,
    text: "Very disappointed. My appointment was cancelled last minute with no explanation. Won't be returning.",
    date: '1 week ago',
    replied: false,
  },
  {
    id: 6,
    name: 'Marcus Webb',
    rating: 5,
    text: 'Phenomenal service as always! They really go above and beyond for their customers.',
    date: '2 weeks ago',
    replied: true,
  },
]

const AVATAR_PALETTES = [
  { bg: 'bg-violet-500/20', text: 'text-violet-300', border: 'border-violet-500/20' },
  { bg: 'bg-sky-500/20', text: 'text-sky-300', border: 'border-sky-500/20' },
  { bg: 'bg-emerald-500/20', text: 'text-emerald-300', border: 'border-emerald-500/20' },
  { bg: 'bg-rose-500/20', text: 'text-rose-300', border: 'border-rose-500/20' },
  { bg: 'bg-amber-500/20', text: 'text-amber-300', border: 'border-amber-500/20' },
  { bg: 'bg-pink-500/20', text: 'text-pink-300', border: 'border-pink-500/20' },
]

function getAvatarPalette(name: string) {
  let hash = 0
  for (let i = 0; i < name.length; i++) {
    hash = name.charCodeAt(i) + ((hash << 5) - hash)
  }
  return AVATAR_PALETTES[Math.abs(hash) % AVATAR_PALETTES.length]
}

function getInitials(name: string) {
  const parts = name.trim().split(' ')
  if (parts.length >= 2) {
    return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase()
  }
  return parts[0].slice(0, 2).toUpperCase()
}

function StarRating({ rating }: { rating: number }) {
  return (
    <div className="flex items-center gap-0.5">
      {[1, 2, 3, 4, 5].map((star) => (
        <svg
          key={star}
          width="13"
          height="13"
          viewBox="0 0 24 24"
          fill={star <= rating ? '#EF9F27' : 'none'}
          stroke={star <= rating ? '#EF9F27' : '#374151'}
          strokeWidth="1.5"
        >
          <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" />
        </svg>
      ))}
    </div>
  )
}

const totalReviews = 24
const avgRating = '4.3'
const needsReplyCount = 6

const hasReviews = true

export default function ReviewsPage() {
  const [filter, setFilter] = useState<FilterType>('all')
  const [expanded, setExpanded] = useState<Set<number>>(new Set())
  const [loadingReplyId, setLoadingReplyId] = useState<number | null>(null)
  const [modalReview, setModalReview] = useState<Review | null>(null)
  const [draftReply, setDraftReply] = useState('')
  const [copySuccess, setCopySuccess] = useState(false)
  const [replyError, setReplyError] = useState<string | null>(null)

  useEffect(() => {
    if (!modalReview) return
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') closeModal()
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [modalReview])

  function closeModal() {
    setModalReview(null)
    setDraftReply('')
    setCopySuccess(false)
  }

  const toggleExpand = (id: number) => {
    setExpanded((prev) => {
      const next = new Set(prev)
      if (next.has(id)) next.delete(id)
      else next.add(id)
      return next
    })
  }

  async function handleDraftReply(review: Review) {
    setLoadingReplyId(review.id)
    setReplyError(null)
    try {
      const res = await fetch('/api/draft-reply', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          reviewText: review.text,
          rating: review.rating,
          reviewerName: review.name,
        }),
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data.error || 'Failed')
      setDraftReply(data.reply)
      setModalReview(review)
    } catch {
      setReplyError('Failed to generate reply. Please try again.')
    } finally {
      setLoadingReplyId(null)
    }
  }

  const filtered = REVIEWS.filter((r) => {
    if (filter === 'needs-reply') return !r.replied
    if (filter === 'replied') return r.replied
    return true
  })

  const filterOptions: { label: string; value: FilterType }[] = [
    { label: 'All', value: 'all' },
    { label: 'Needs Reply', value: 'needs-reply' },
    { label: 'Replied', value: 'replied' },
  ]

  return (
    <div className="min-h-screen bg-ominvo-black flex flex-col">

      {/* ── Top nav ─────────────────────────────────────────── */}
      <header className="flex items-center justify-between px-6 py-5 md:px-12 border-b border-white/[0.08]">
        <div className="flex items-center gap-8">
          <Link href="/">
            <Image
              src="/brand/ominvo-logo-horizontal.svg"
              alt="Ominvo"
              width={140}
              height={36}
              priority
            />
          </Link>
          <nav className="hidden md:flex items-center gap-5">
            <Link
              href="/dashboard"
              className="text-gray-400 text-sm hover:text-white transition-colors"
            >
              Dashboard
            </Link>
            <span className="text-white text-sm font-medium">Reviews</span>
          </nav>
        </div>
        <form action="/api/auth/logout" method="post">
          <button
            type="submit"
            className="text-sm border border-white/20 rounded-lg px-4 py-2 text-white hover:bg-white/5 transition-colors"
          >
            Logout
          </button>
        </form>
      </header>

      {/* ── Main content ────────────────────────────────────── */}
      <main className="flex-1 px-6 py-10 md:px-12">
        <div className="max-w-4xl mx-auto">

          {/* Page header */}
          <div className="flex items-start justify-between gap-4 mb-10">
            <div>
              <h1 className="font-serif text-[2rem] font-semibold text-white leading-tight">
                Reviews
              </h1>
              <p className="text-gray-400 text-sm mt-1.5">
                Manage and respond to your customer reviews
              </p>
            </div>

            {/* Connect button — disabled with tooltip */}
            <div className="relative group flex-shrink-0">
              <button
                disabled
                className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/[0.03] px-5 py-2.5 text-sm text-gray-500 cursor-not-allowed select-none"
              >
                <svg
                  width="13"
                  height="13"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                >
                  <rect x="3" y="11" width="18" height="11" rx="2" ry="2" />
                  <path d="M7 11V7a5 5 0 0 1 10 0v4" />
                </svg>
                Connect Google Business
              </button>
              {/* Tooltip */}
              <div className="pointer-events-none absolute right-0 top-full mt-2 z-20 opacity-0 group-hover:opacity-100 transition-opacity duration-150">
                <div className="rounded-lg border border-white/10 bg-white/10 px-3 py-2 text-xs text-gray-300 whitespace-nowrap backdrop-blur-sm">
                  Available after GBP verification
                </div>
              </div>
            </div>
          </div>

          {hasReviews ? (
            <>
              {/* Stats row */}
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-8">
                <div className="bg-white/5 border border-white/10 rounded-2xl px-6 py-5">
                  <p className="text-[11px] uppercase tracking-widest text-gray-500 mb-3">Total Reviews</p>
                  <p className="font-semibold text-white text-[2.25rem] leading-none">{totalReviews}</p>
                </div>
                <div className="bg-white/5 border border-white/10 rounded-2xl px-6 py-5">
                  <p className="text-[11px] uppercase tracking-widest text-gray-500 mb-3">Average Rating</p>
                  <div className="flex items-end gap-2.5">
                    <p className="font-semibold text-white text-[2.25rem] leading-none">{avgRating}</p>
                    <svg width="22" height="22" viewBox="0 0 24 24" fill="#EF9F27" stroke="#EF9F27" strokeWidth="0.5" className="mb-1">
                      <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" />
                    </svg>
                  </div>
                </div>
                <div className="bg-white/5 border border-white/10 rounded-2xl px-6 py-5">
                  <p className="text-[11px] uppercase tracking-widest text-gray-500 mb-3">Needs Reply</p>
                  <div className="flex items-end gap-3">
                    <p className="font-semibold text-white text-[2.25rem] leading-none">{needsReplyCount}</p>
                    <span className="mb-1 inline-flex items-center rounded-full bg-amber-500/10 border border-amber-500/20 px-2.5 py-1 text-[11px] font-medium text-amber-400">
                      Action needed
                    </span>
                  </div>
                </div>
              </div>

              {/* Filter pills */}
              <div className="flex items-center gap-2 mb-6">
                {filterOptions.map((opt) => (
                  <button
                    key={opt.value}
                    onClick={() => setFilter(opt.value)}
                    className={`inline-flex items-center gap-1.5 rounded-full px-4 py-1.5 text-sm font-medium transition-all duration-150 ${
                      filter === opt.value
                        ? 'bg-white text-black'
                        : 'border border-white/20 text-gray-400 hover:text-white hover:border-white/40'
                    }`}
                  >
                    {opt.label}
                    {opt.value === 'needs-reply' && needsReplyCount > 0 && (
                      <span
                        className={`inline-flex items-center justify-center w-4 h-4 rounded-full text-[10px] font-semibold ${
                          filter === 'needs-reply' ? 'bg-black/15 text-black' : 'bg-amber-500/20 text-amber-400'
                        }`}
                      >
                        {needsReplyCount}
                      </span>
                    )}
                  </button>
                ))}
              </div>

              {/* Review cards */}
              <div className="space-y-3">
                {filtered.length === 0 ? (
                  <div className="bg-white/5 border border-white/10 rounded-2xl py-16 text-center">
                    <p className="text-gray-500 text-sm">No reviews match this filter.</p>
                  </div>
                ) : (
                  filtered.map((review) => {
                    const palette = getAvatarPalette(review.name)
                    const initials = getInitials(review.name)
                    const isExpanded = expanded.has(review.id)
                    const isGenerating = loadingReplyId === review.id
                    return (
                      <div
                        key={review.id}
                        className="bg-white/5 border border-white/10 rounded-2xl p-5 transition-colors duration-150 hover:bg-white/[0.07]"
                      >
                        <div className="flex items-start gap-4">
                          <div
                            className={`flex-shrink-0 w-10 h-10 rounded-full ${palette.bg} border ${palette.border} flex items-center justify-center`}
                          >
                            <span className={`text-xs font-semibold ${palette.text}`}>{initials}</span>
                          </div>
                          <div className="flex-1 min-w-0">
                            <div className="flex items-start justify-between gap-3 mb-1.5">
                              <div className="flex items-center gap-2 flex-wrap">
                                <span className="text-white text-sm font-medium">{review.name}</span>
                                <span className="rounded-full bg-white/5 border border-white/10 px-2 py-0.5 text-[11px] text-gray-400">Google</span>
                                {review.replied ? (
                                  <span className="rounded-full bg-emerald-500/10 border border-emerald-500/20 px-2.5 py-0.5 text-[11px] font-medium text-emerald-400">Replied</span>
                                ) : (
                                  <span className="rounded-full bg-amber-500/10 border border-amber-500/20 px-2.5 py-0.5 text-[11px] font-medium text-amber-400">Needs Reply</span>
                                )}
                              </div>
                              <span className="flex-shrink-0 text-[11px] text-gray-500 pt-0.5">{review.date}</span>
                            </div>
                            <div className="mb-2.5">
                              <StarRating rating={review.rating} />
                            </div>
                            <p className={`text-gray-300 text-sm leading-relaxed ${isExpanded ? '' : 'line-clamp-2'}`}>
                              {review.text}
                            </p>
                            <div className="flex items-center gap-4 mt-3">
                              <button
                                onClick={() => toggleExpand(review.id)}
                                className="text-xs text-gray-500 hover:text-gray-300 transition-colors"
                              >
                                {isExpanded ? 'Show less' : 'Read more'}
                              </button>
                              {!review.replied && (
                                <button
                                  disabled={isGenerating}
                                  onClick={() => handleDraftReply(review)}
                                  className={`inline-flex items-center gap-1.5 rounded-full bg-white text-black text-xs font-semibold px-4 py-1.5 transition-colors ${
                                    isGenerating ? 'opacity-70 cursor-not-allowed' : 'hover:bg-gray-100'
                                  }`}
                                >
                                  {isGenerating ? (
                                    <>
                                      <Loader2 size={14} className="animate-spin" />
                                      Generating...
                                    </>
                                  ) : (
                                    <>
                                      <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                                        <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
                                      </svg>
                                      Draft AI Reply
                                    </>
                                  )}
                                </button>
                              )}
                            </div>
                          </div>
                        </div>
                      </div>
                    )
                  })
                )}
              </div>

              {replyError && (
                <p className="text-red-400 text-xs mt-3">{replyError}</p>
              )}
            </>
          ) : (
            <div className="flex flex-col items-center justify-center min-h-[400px]">
              <div className="bg-white/5 border border-white/10 rounded-2xl p-12 flex flex-col items-center text-center max-w-md w-full">
                <Inbox size={48} className="text-gray-600 mb-6" />
                <h2 className="text-white font-semibold text-xl mb-3">No reviews yet</h2>
                <p className="text-gray-400 text-sm mb-8 max-w-sm">Connect your Google Business Profile to start collecting and managing reviews.</p>
                <button disabled className="flex items-center gap-2 bg-white/10 text-gray-500 rounded-full px-6 py-2 text-sm cursor-not-allowed">
                  <Lock size={14} />
                  Connect Google Business Profile
                </button>
              </div>
            </div>
          )}

        </div>
      </main>

      {/* ── AI Reply Modal ───────────────────────────────────── */}
      {modalReview && (
        <div
          className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-4"
          onClick={closeModal}
        >
          <div
            className="bg-[#111111] border border-white/10 rounded-2xl p-6 w-full max-w-lg"
            onClick={(e) => e.stopPropagation()}
          >
            {/* Modal header */}
            <div className="flex items-center justify-between mb-5">
              <h3 className="text-white font-semibold">AI Reply Draft</h3>
              <button
                onClick={closeModal}
                className="text-gray-400 hover:text-white transition-colors"
              >
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <line x1="18" y1="6" x2="6" y2="18" />
                  <line x1="6" y1="6" x2="18" y2="18" />
                </svg>
              </button>
            </div>

            {/* Reviewer info */}
            <div className="flex items-center gap-3 mb-5">
              <div
                className={`flex-shrink-0 w-8 h-8 rounded-full ${getAvatarPalette(modalReview.name).bg} border ${getAvatarPalette(modalReview.name).border} flex items-center justify-center`}
              >
                <span className={`text-[11px] font-semibold ${getAvatarPalette(modalReview.name).text}`}>
                  {getInitials(modalReview.name)}
                </span>
              </div>
              <div>
                <p className="text-white text-sm font-medium">{modalReview.name}</p>
                <StarRating rating={modalReview.rating} />
              </div>
            </div>

            {/* Reply textarea */}
            <p className="text-gray-400 text-sm mb-2">Your reply:</p>
            <textarea
              value={draftReply}
              onChange={(e) => setDraftReply(e.target.value)}
              className="w-full bg-white/5 border border-white/10 rounded-xl p-4 text-white text-sm resize-none min-h-[120px] focus:outline-none focus:border-white/30 transition-colors"
            />
            <p className="text-gray-500 text-xs mt-1.5">
              Edit before posting — paste this into your Google Business reply.
            </p>

            {/* Actions */}
            <div className="flex items-center justify-end gap-3 mt-4">
              <button
                onClick={closeModal}
                className="border border-white/20 text-gray-400 hover:text-white rounded-full px-5 py-2 text-sm transition-colors"
              >
                Close
              </button>
              <button
                onClick={() => {
                  navigator.clipboard.writeText(draftReply)
                  setCopySuccess(true)
                  setTimeout(() => setCopySuccess(false), 2000)
                }}
                className="inline-flex items-center gap-1.5 bg-white text-black rounded-full px-5 py-2 text-sm font-medium hover:bg-gray-100 transition-colors"
              >
                {copySuccess ? (
                  <>
                    <Check size={13} />
                    Copied!
                  </>
                ) : (
                  'Copy Reply'
                )}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
