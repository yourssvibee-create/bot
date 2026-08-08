'use client'

import { useState, useEffect } from 'react'
import { useRouter, useSearchParams } from 'next/navigation'
import Link from 'next/link'
import { Inbox, Lock, Loader2, Check, X } from 'lucide-react'
import { formatTimeAgo } from '@/components/dashboard/StatsBar'
import type { Review } from '@/types/reviews'
import ServiceOutageBanner from '@/components/ui/ServiceOutageBanner'

type FilterType = 'all' | 'needs-reply' | 'replied'

interface Props {
  subscriptionTier: string
  aiRepliesUsed: number
  gbpConnectedAt: string | null
  gbpLocationName: string | null
  reviews: Review[]
  now: Date
}

const GBP_MESSAGES: Record<string, string> = {
  connected: 'Google Business Profile connected.',
  connected_no_account:
    'Connected, but no Business Profile was found on that Google account.',
  connected_no_location:
    'Connected, but we couldn\'t identify your Business Profile listing yet. Open Settings to retry.',
  denied: 'Connection cancelled.',
}

function getGbpMessage(reason: string): string {
  return GBP_MESSAGES[reason] ?? 'Connection failed. Please try again.'
}

type GbpVariant = 'success' | 'warning' | 'error'

const GBP_VARIANT_CLASSES: Record<GbpVariant, string> = {
  success: 'bg-emerald-500/10 border-emerald-500/20 text-emerald-400',
  warning: 'bg-amber-500/10 border-amber-500/20 text-amber-400',
  error: 'bg-red-500/10 border-red-500/20 text-red-400',
}

function getGbpVariant(reason: string): GbpVariant {
  if (reason === 'connected') return 'success'
  if (reason === 'connected_no_account') return 'warning'
  if (reason === 'connected_no_location') return 'warning'
  return 'error'
}

function formatConnectedDate(iso: string): string {
  return new Date(iso).toLocaleDateString('en-GB', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  })
}

function getResponseUrgency(review: Review, now: Date): 'urgent' | 'overdue' | null {
  if (review.replied) return null
  const hoursElapsed = (now.getTime() - review.createdAt.getTime()) / (1000 * 60 * 60)
  if (hoursElapsed <= 4) return 'urgent'
  return 'overdue'
}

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

export default function ReviewsClient({ subscriptionTier, aiRepliesUsed, gbpConnectedAt, gbpLocationName, reviews, now }: Props) {
  const router = useRouter()
  const searchParams = useSearchParams()
  const gbpReason = searchParams.get('gbp')
  const hasReviews = reviews.length > 0
  const [gbpMessageDismissed, setGbpMessageDismissed] = useState(false)
  const [filter, setFilter] = useState<FilterType>('all')
  const [expanded, setExpanded] = useState<Set<string>>(new Set())
  const [loadingReplyId, setLoadingReplyId] = useState<string | null>(null)
  const [modalReview, setModalReview] = useState<Review | null>(null)
  const [draftReply, setDraftReply] = useState('')
  const [aiResponseId, setAiResponseId] = useState<string | null>(null)
  const [postingReply, setPostingReply] = useState(false)
  const [postReplyError, setPostReplyError] = useState<string | null>(null)
  const [postedReplyIds, setPostedReplyIds] = useState<Set<string>>(new Set())
  const [copySuccess, setCopySuccess] = useState(false)
  const [replyError, setReplyError] = useState<string | null>(null)
  const [aiError, setAiError] = useState<string | null>(null)
  const [repliesUsed, setRepliesUsed] = useState(aiRepliesUsed)
  const [showBadOnly, setShowBadOnly] = useState(false)
  const [tone, setTone] = useState<'professional' | 'friendly' | 'apologetic' | 'concise'>('professional')
  const [activeSection, setActiveSection] = useState<'reviews' | 'queue'>('reviews')
  const [syncStatus, setSyncStatus] = useState<'idle' | 'syncing' | 'success' | 'error'>('idle')
  const [syncMessage, setSyncMessage] = useState<string | null>(null)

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
    setAiResponseId(null)
    setPostingReply(false)
    setPostReplyError(null)
    setCopySuccess(false)
  }

  const toggleExpand = (id: string) => {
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
    setAiError(null)
    try {
      const res = await fetch('/api/draft-reply', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          reviewText: review.text,
          rating: review.rating,
          reviewerName: review.name,
          reviewId: review.id,
          tone,
        }),
      })
      if (res.status === 403) {
        const err = await res.json()
        if (err.error === 'limit_reached') {
          setRepliesUsed(5)
          return
        }
      }
      const data = await res.json()
      if (!res.ok || data.error) {
        setAiError(data.message || 'AI replies are temporarily unavailable. Try again in a few minutes.')
        return
      }
      setAiError(null)
      setDraftReply(data.reply)
      setAiResponseId(data.id)
      setModalReview(review)
      setRepliesUsed(prev => prev + 1)
    } catch {
      setAiError('AI replies are temporarily unavailable. Try again in a few minutes.')
    } finally {
      setLoadingReplyId(null)
    }
  }

  async function handlePostReply() {
    if (!aiResponseId || !modalReview) return
    setPostingReply(true)
    setPostReplyError(null)
    try {
      const res = await fetch('/api/post-reply', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ai_response_id: aiResponseId, posted_text: draftReply }),
      })
      if (res.status === 401) {
        router.push('/login')
        return
      }
      const data = await res.json()
      if (!res.ok) {
        setPostReplyError(data.message || 'Failed to post reply. Try again.')
        return
      }
      setPostedReplyIds(prev => new Set(prev).add(modalReview.id))
      closeModal()
    } catch {
      setPostReplyError('Failed to post reply. Try again.')
    } finally {
      setPostingReply(false)
    }
  }

  async function handleSyncNow() {
    setSyncStatus('syncing')
    setSyncMessage(null)
    try {
      const res = await fetch('/api/gbp/sync', { method: 'POST' })
      const data = await res.json()
      if (!res.ok) {
        setSyncStatus('error')
        setSyncMessage(data.error === 'not_connected'
          ? 'Reconnect your Google Business Profile in Settings to sync.'
          : 'Sync failed. Try again in a moment.')
        return
      }
      setSyncStatus('success')
      setSyncMessage(`Synced — ${data.fetched} reviews fetched, ${data.upserted} saved.`)
      router.refresh()
    } catch {
      setSyncStatus('error')
      setSyncMessage('Sync failed. Try again in a moment.')
    } finally {
      setTimeout(() => {
        setSyncStatus('idle')
        setSyncMessage(null)
      }, 4000)
    }
  }

  const liveNeedsReplyCount = reviews.filter(r => !r.replied && !postedReplyIds.has(r.id)).length

  const filtered = reviews.filter((r) => {
    if (showBadOnly && r.rating > 3) return false
    if (filter === 'needs-reply') return !r.replied && !postedReplyIds.has(r.id)
    if (filter === 'replied') return r.replied
    return true
  })

  const filterOptions: { label: string; value: FilterType }[] = [
    { label: 'All', value: 'all' },
    { label: 'Needs Reply', value: 'needs-reply' },
    { label: 'Replied', value: 'replied' },
  ]

  return (
    <>
      {gbpReason && !gbpMessageDismissed && (
        <div
          className={`flex items-center gap-2 rounded-lg border p-3 w-full mb-4 ${GBP_VARIANT_CLASSES[getGbpVariant(gbpReason)]}`}
        >
          <p className="text-sm flex-1">{getGbpMessage(gbpReason)}</p>
          <button
            onClick={() => setGbpMessageDismissed(true)}
            className="flex-shrink-0 hover:opacity-75 transition-opacity"
            aria-label="Dismiss"
          >
            <X size={14} />
          </button>
        </div>
      )}

      <div className="bg-white/5 border border-white/10 rounded-2xl p-6 mb-6">
        {gbpConnectedAt ? (
          <div className="flex items-start justify-between gap-4">
            <div>
              <h2 className="text-white font-semibold text-base mb-1.5">Google Business Profile connected</h2>
              <p className="text-gray-400 text-sm">
                {gbpLocationName ?? 'Location not yet identified'}
              </p>
              <p className="text-gray-500 text-xs mt-1">
                Connected {formatConnectedDate(gbpConnectedAt)}
              </p>
              <a
                href="/settings"
                className="text-gray-400 text-xs mt-2 inline-block underline hover:text-gray-300 transition-colors"
              >
                Manage in Settings
              </a>
            </div>
            <div className="flex-shrink-0 flex flex-col items-end gap-2">
              <button
                onClick={handleSyncNow}
                disabled={syncStatus === 'syncing'}
                className="inline-flex items-center gap-1.5 px-4 py-2 bg-white/10 border border-white/15 text-white text-xs font-medium rounded-full hover:bg-white/15 transition-colors disabled:opacity-60"
              >
                {syncStatus === 'syncing' && <Loader2 size={12} className="animate-spin" />}
                {syncStatus === 'syncing' ? 'Syncing…' : 'Sync now'}
              </button>
              {syncMessage && (
                <p className={`text-xs text-right max-w-[220px] ${syncStatus === 'error' ? 'text-red-400' : 'text-emerald-400'}`}>
                  {syncMessage}
                </p>
              )}
            </div>
          </div>
        ) : (
          <>
            <h2 className="text-white font-semibold text-base mb-1.5">Connect your Google Business Profile</h2>
            <p className="text-gray-400 text-sm mb-4 max-w-lg">
              Ominvo needs access to read your reviews and post replies on your behalf. You can disconnect at any time from Settings.
            </p>
            <a
              href="/api/gbp/connect"
              className="inline-flex items-center justify-center px-5 py-2.5 bg-white text-black text-sm font-medium rounded-full hover:bg-gray-100 transition-colors"
            >
              Connect Google Business Profile
            </a>
          </>
        )}
      </div>

      {hasReviews ? (
        <>

          {/* ── MOBILE controls (below md) ── */}
          <div className="md:hidden mb-6 space-y-4">

            {/* Platform */}
            <div>
              <p className="text-[10px] uppercase tracking-widest text-gray-600 mb-2">Platform</p>
              <div className="flex items-center gap-1.5 overflow-x-auto pb-0.5">
                <button
                  onClick={() => setActiveSection('reviews')}
                  className={`inline-flex items-center gap-1 rounded-full px-3 py-1 text-xs font-medium flex-shrink-0 transition-all ${
                    activeSection === 'reviews' ? 'bg-white text-black' : 'border border-white/20 text-gray-400'
                  }`}
                >
                  <svg width="10" height="10" viewBox="0 0 24 24" fill="currentColor"><path d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/><path d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/><path d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l3.66-2.84z"/><path d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/></svg>
                  Google
                  <span className="inline-flex items-center justify-center w-3.5 h-3.5 rounded-full bg-black/15 text-black text-[9px] font-semibold">{reviews.length}</span>
                </button>
                <div className="inline-flex items-center gap-1 rounded-full border border-white/10 px-3 py-1 text-xs text-gray-600 cursor-not-allowed select-none flex-shrink-0">
                  Facebook <span className="text-[9px] border border-white/10 rounded-full px-1.5 py-0.5">Soon</span>
                </div>
                <div className="inline-flex items-center gap-1 rounded-full border border-white/10 px-3 py-1 text-xs text-gray-600 cursor-not-allowed select-none flex-shrink-0">
                  Trustpilot <span className="text-[9px] border border-white/10 rounded-full px-1.5 py-0.5">Soon</span>
                </div>
                <button
                  onClick={() => setActiveSection('queue')}
                  className={`inline-flex flex-shrink-0 items-center gap-1 rounded-full px-3 py-1 text-xs font-medium transition-colors ${
                    activeSection === 'queue' && subscriptionTier === 'gigachad'
                      ? 'bg-[#F5B84B] text-black'
                      : subscriptionTier !== 'gigachad'
                      ? 'bg-white/5 text-gray-500 border border-white/10 cursor-pointer'
                      : 'bg-white/5 text-gray-400 border border-white/10 hover:text-white'
                  }`}
                >
                  {subscriptionTier !== 'gigachad' && <Lock className="w-3 h-3 flex-shrink-0" />}
                  Approval Queue
                </button>
              </div>
            </div>

            {activeSection === 'reviews' && (
              <>
                {/* Filter */}
                <div>
                  <p className="text-[10px] uppercase tracking-widest text-gray-600 mb-2">Filter</p>
                  <div className="flex items-center gap-1.5 flex-wrap">
                    {filterOptions.map((opt) => (
                      <button
                        key={opt.value}
                        onClick={() => setFilter(opt.value)}
                        className={`inline-flex items-center gap-1 rounded-full px-3 py-1 text-xs font-medium transition-all duration-150 ${
                          filter === opt.value
                            ? 'bg-white text-black'
                            : 'border border-white/20 text-gray-400 hover:text-white hover:border-white/40'
                        }`}
                      >
                        {opt.label}
                        {opt.value === 'needs-reply' && liveNeedsReplyCount > 0 && (
                          <span className={`inline-flex items-center justify-center w-3.5 h-3.5 rounded-full text-[9px] font-semibold ${
                            filter === 'needs-reply' ? 'bg-black/15 text-black' : 'bg-amber-500/20 text-amber-400'
                          }`}>
                            {liveNeedsReplyCount}
                          </span>
                        )}
                      </button>
                    ))}
                    <div className="flex items-center rounded-full border border-white/10 bg-white/5 p-0.5 ml-auto">
                      <button onClick={() => setShowBadOnly(false)} className={`rounded-full px-2.5 py-0.5 text-[10px] font-medium transition-all ${!showBadOnly ? 'bg-[#F5B84B] text-black' : 'text-gray-500'}`}>All</button>
                      <button onClick={() => setShowBadOnly(true)} className={`rounded-full px-2.5 py-0.5 text-[10px] font-medium transition-all ${showBadOnly ? 'bg-[#F5B84B] text-black' : 'text-gray-500'}`}>1–3★</button>
                    </div>
                  </div>
                </div>

                {/* Tone */}
                <div>
                  <p className="text-[10px] uppercase tracking-widest text-gray-600 mb-2">Reply Tone</p>
                  <div className="flex items-center gap-1.5 flex-wrap">
                    {subscriptionTier === 'gigachad' ? (
                      <div className="inline-flex items-center gap-2 rounded-full border border-[#F5B84B]/30 bg-[#F5B84B]/10 px-3 py-1">
                        <span className="relative flex h-2 w-2">
                          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-[#F5B84B] opacity-75" />
                          <span className="relative inline-flex rounded-full h-2 w-2 bg-[#F5B84B]" />
                        </span>
                        <span className="text-xs text-[#F5B84B] font-medium">Learning your voice</span>
                      </div>
                    ) : (
                      ([
                        { value: 'professional', label: 'Professional' },
                        { value: 'friendly', label: 'Friendly' },
                        { value: 'apologetic', label: 'Apologetic' },
                        { value: 'concise', label: 'Concise' },
                      ] as const).map((t) => (
                        <button
                          key={t.value}
                          onClick={() => setTone(t.value)}
                          className={`rounded-full px-3 py-1 text-xs font-medium transition-all border ${
                            tone === t.value
                              ? 'bg-[#F5B84B] text-black border-[#F5B84B]'
                              : 'border-white/15 text-gray-400 hover:text-white hover:border-white/30'
                          }`}
                        >
                          {t.label}
                        </button>
                      ))
                    )}
                  </div>
                </div>
              </>
            )}

          </div>

          {/* ── DESKTOP controls (md and above) ── */}
          <div className="hidden md:block mb-6">

            {/* Platform tabs */}
            <div className="mb-4">
              <p className="text-[10px] uppercase tracking-widest text-gray-600 mb-2">Platform</p>
              <div className="flex items-center gap-2">
                <button
                  onClick={() => setActiveSection('reviews')}
                  className={`inline-flex items-center gap-1.5 rounded-full px-4 py-1.5 text-sm font-medium transition-all ${
                    activeSection === 'reviews' ? 'bg-white text-black' : 'border border-white/20 text-gray-400 hover:text-white'
                  }`}
                >
                  <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor"><path d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/><path d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/><path d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l3.66-2.84z"/><path d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/></svg>
                  Google
                  <span className="inline-flex items-center justify-center w-4 h-4 rounded-full bg-black/15 text-black text-[10px] font-semibold">{reviews.length}</span>
                </button>
                <div className="inline-flex items-center gap-1.5 rounded-full border border-white/10 px-4 py-1.5 text-sm text-gray-600 cursor-not-allowed select-none">
                  Facebook <span className="text-[10px] border border-white/10 rounded-full px-1.5 py-0.5 text-gray-600">Soon</span>
                </div>
                <div className="inline-flex items-center gap-1.5 rounded-full border border-white/10 px-4 py-1.5 text-sm text-gray-600 cursor-not-allowed select-none">
                  Trustpilot <span className="text-[10px] border border-white/10 rounded-full px-1.5 py-0.5 text-gray-600">Soon</span>
                </div>
                <button
                  onClick={() => setActiveSection('queue')}
                  className={`flex-shrink-0 flex items-center gap-1.5 px-4 py-1.5 rounded-full text-sm font-medium transition-colors ${
                    activeSection === 'queue' && subscriptionTier === 'gigachad'
                      ? 'bg-[#F5B84B] text-black'
                      : subscriptionTier !== 'gigachad'
                      ? 'bg-white/5 text-gray-500 border border-white/10 cursor-pointer'
                      : 'bg-white/5 text-gray-400 border border-white/10 hover:text-white'
                  }`}
                >
                  {subscriptionTier !== 'gigachad' && <Lock className="w-3 h-3 flex-shrink-0" />}
                  Approval Queue
                </button>
              </div>
            </div>

            {activeSection === 'reviews' && (
              <>
                {/* Filter + Show toggle */}
                <div className="mb-4">
                  <p className="text-[10px] uppercase tracking-widest text-gray-600 mb-2">Filter</p>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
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
                          {opt.value === 'needs-reply' && liveNeedsReplyCount > 0 && (
                            <span className={`inline-flex items-center justify-center w-4 h-4 rounded-full text-[10px] font-semibold ${
                              filter === 'needs-reply' ? 'bg-black/15 text-black' : 'bg-amber-500/20 text-amber-400'
                            }`}>
                              {liveNeedsReplyCount}
                            </span>
                          )}
                        </button>
                      ))}
                    </div>
                    <div className="flex items-center rounded-full border border-white/10 bg-white/5 p-0.5">
                      <button onClick={() => setShowBadOnly(false)} className={`rounded-full px-3 py-1 text-[11px] font-medium transition-all ${!showBadOnly ? 'bg-[#F5B84B] text-black' : 'text-gray-500 hover:text-gray-300'}`}>All</button>
                      <button onClick={() => setShowBadOnly(true)} className={`rounded-full px-3 py-1 text-[11px] font-medium transition-all ${showBadOnly ? 'bg-[#F5B84B] text-black' : 'text-gray-500 hover:text-gray-300'}`}>1–3 ★ only</button>
                    </div>
                  </div>
                </div>

                {/* Tone selector */}
                <div className="flex items-center gap-3">
                  <span className="text-xs text-gray-500 flex-shrink-0">Reply tone:</span>
                  <div className="flex items-center gap-2">
                    {subscriptionTier === 'gigachad' ? (
                      <div className="inline-flex items-center gap-2 rounded-full border border-[#F5B84B]/30 bg-[#F5B84B]/10 px-3 py-1">
                        <span className="relative flex h-2 w-2">
                          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-[#F5B84B] opacity-75" />
                          <span className="relative inline-flex rounded-full h-2 w-2 bg-[#F5B84B]" />
                        </span>
                        <span className="text-xs text-[#F5B84B] font-medium">Learning your voice</span>
                      </div>
                    ) : (
                      ([
                        { value: 'professional', label: 'Professional' },
                        { value: 'friendly', label: 'Friendly' },
                        { value: 'apologetic', label: 'Apologetic' },
                        { value: 'concise', label: 'Concise' },
                      ] as const).map((t) => (
                        <button
                          key={t.value}
                          onClick={() => setTone(t.value)}
                          className={`rounded-full px-3 py-1 text-xs font-medium transition-all border ${
                            tone === t.value
                              ? 'bg-[#F5B84B] text-black border-[#F5B84B]'
                              : 'border-white/15 text-gray-400 hover:text-white hover:border-white/30'
                          }`}
                        >
                          {t.label}
                        </button>
                      ))
                    )}
                  </div>
                </div>
              </>
            )}

          </div>

          {/* Review cards */}
          {activeSection === 'reviews' && (
            <>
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
                    const urgency = getResponseUrgency(review, now)
                    return (
                      <div
                        key={review.id}
                        className={`bg-white/5 rounded-2xl p-5 transition-colors duration-150 hover:bg-white/[0.07] border ${
                          urgency === 'urgent'
                            ? 'border-[#F5B84B]/60 border-l-[3px]'
                            : urgency === 'overdue'
                            ? 'border-red-500/40 border-l-[3px]'
                            : 'border-white/10'
                        }`}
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
                                {review.replied || postedReplyIds.has(review.id) ? (
                                  <span className="rounded-full bg-emerald-500/10 border border-emerald-500/20 px-2.5 py-0.5 text-[11px] font-medium text-emerald-400">Replied</span>
                                ) : (
                                  <span className="rounded-full bg-amber-500/10 border border-amber-500/20 px-2.5 py-0.5 text-[11px] font-medium text-amber-400">Needs Reply</span>
                                )}
                              </div>
                              <div className="flex items-center gap-1.5 flex-shrink-0">
                                {urgency === 'urgent' && (
                                  <span className="inline-flex items-center rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/30 px-2 py-0.5 text-[10px] font-medium text-[#F5B84B]">
                                    ⏱ Respond now
                                  </span>
                                )}
                                {urgency === 'overdue' && (
                                  <span className="inline-flex items-center rounded-full bg-red-500/10 border border-red-500/20 px-2 py-0.5 text-[10px] font-medium text-red-400">
                                    Overdue
                                  </span>
                                )}
                                <span className="text-[11px] text-gray-500 pt-0.5">{formatTimeAgo(review.createdAt, now)}</span>
                              </div>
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
                              {!review.replied && !postedReplyIds.has(review.id) && (
                                subscriptionTier === 'noob' && repliesUsed >= 5 ? (
                                  <Link
                                    href="/settings"
                                    className="text-xs text-yellow-400 hover:underline"
                                  >
                                    You&apos;ve used 5/5 free AI replies this month. Upgrade to Chad for unlimited.
                                  </Link>
                                ) : (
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
                                )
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
            {aiError && (
              <ServiceOutageBanner message={aiError} onDismiss={() => setAiError(null)} />
            )}
            </>
          )}

          {activeSection === 'queue' && (
            subscriptionTier === 'gigachad' ? (
              <div className="bg-white/5 border border-white/10 rounded-2xl py-16 flex flex-col items-center text-center">
                <div className="w-12 h-12 rounded-full bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center mb-4">
                  <Check size={20} className="text-emerald-400" />
                </div>
                <p className="text-white text-sm font-medium mb-2">Reply Queue</p>
                <p className="text-gray-500 text-sm max-w-xs">Auto-reply scheduling coming soon. Ominvo will queue and post replies at optimal times.</p>
              </div>
            ) : (
              <div className="relative rounded-2xl overflow-hidden">
                {/* Blurred mock queue behind */}
                <div className="blur-sm pointer-events-none select-none p-6 space-y-3">
                  {[
                    { name: 'Sarah M.', stars: 5, preview: 'Amazing experience, will definitely...' },
                    { name: 'Mike K.', stars: 3, preview: 'Waited longer than expected but...' },
                    { name: 'Emma R.', stars: 2, preview: 'Disappointed with the service...' },
                  ].map((item) => (
                    <div key={item.name}
                      className="bg-white/5 border border-white/10 rounded-xl p-4 flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-white">{item.name}</p>
                        <p className="text-xs text-gray-400 mt-0.5">{item.preview}</p>
                      </div>
                      <div className="flex gap-2 flex-shrink-0">
                        <div className="px-3 py-1.5 bg-[#F5B84B] text-black text-xs font-semibold rounded-full">Approve</div>
                        <div className="px-3 py-1.5 bg-white/5 border border-white/10 text-gray-400 text-xs rounded-full">Skip</div>
                      </div>
                    </div>
                  ))}
                </div>
                {/* Lock overlay */}
                <div className="absolute inset-0 flex flex-col items-center justify-center gap-3 bg-[#0A0A0A]/60 rounded-2xl">
                  <Lock className="w-5 h-5 text-gray-400" />
                  <p className="text-sm text-gray-300 font-medium">GigaChad feature</p>
                  <p className="text-xs text-gray-500 max-w-xs text-center">
                    One-tap reply approval for every incoming review
                  </p>
                  <Link href="/settings"
                    className="mt-1 px-4 py-1.5 bg-white text-black text-sm font-medium rounded-full hover:bg-gray-100 transition-colors">
                    Upgrade to GigaChad
                  </Link>
                </div>
              </div>
            )
          )}

        </>
      ) : (
        <div className="flex flex-col items-center justify-center min-h-[400px]">
          <div className="bg-white/5 border border-white/10 rounded-2xl p-12 flex flex-col items-center text-center max-w-md w-full">
            <Inbox size={48} className="text-gray-600 mb-6" />
            {gbpConnectedAt ? (
              <>
                <h2 className="text-white font-semibold text-xl mb-3">No reviews yet</h2>
                <p className="text-gray-400 text-sm mb-8 max-w-sm">Your Google Business Profile is connected. New reviews will sync here automatically — we&apos;ll email you when one lands.</p>
              </>
            ) : (
              <>
                <h2 className="text-white font-semibold text-xl mb-3">No reviews yet</h2>
                <p className="text-gray-400 text-sm mb-8 max-w-sm">Connect your Google Business Profile to start collecting and managing reviews.</p>
                <a
                  href="/api/gbp/connect"
                  className="inline-flex items-center justify-center px-5 py-2.5 bg-white text-black text-sm font-medium rounded-full hover:bg-gray-100 transition-colors"
                >
                  Connect Google Business Profile
                </a>
              </>
            )}
          </div>
        </div>
      )}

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
              Edit before posting — Post Reply sends this straight to Google.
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
                className="inline-flex items-center gap-1.5 border border-white/20 text-gray-300 hover:text-white rounded-full px-5 py-2 text-sm transition-colors"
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
              <button
                onClick={handlePostReply}
                disabled={postingReply || draftReply.trim() === ''}
                className={`inline-flex items-center gap-1.5 bg-white text-black rounded-full px-5 py-2 text-sm font-medium transition-colors ${
                  postingReply || draftReply.trim() === '' ? 'opacity-70 cursor-not-allowed' : 'hover:bg-gray-100'
                }`}
              >
                {postingReply ? (
                  <>
                    <Loader2 size={13} className="animate-spin" />
                    Posting...
                  </>
                ) : (
                  'Post Reply'
                )}
              </button>
            </div>
            {postReplyError && (
              <p className="text-red-400 text-xs mt-2 text-right">{postReplyError}</p>
            )}
          </div>
        </div>
      )}
    </>
  )
}
