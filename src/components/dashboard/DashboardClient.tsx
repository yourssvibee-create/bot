'use client'

import { useEffect, useState, type ReactNode } from 'react'
import Link from 'next/link'
import { Lock } from 'lucide-react'
import StatsBar from '@/components/dashboard/StatsBar'
import RoiCards from '@/components/dashboard/RoiCards'
import RatingTrend from '@/components/dashboard/RatingTrend'
import CompetitorPanel from '@/components/dashboard/CompetitorPanel'
import type { Review } from '@/types/reviews'

interface TimingSnapshot {
  peakReviewHour: number | null
  avgResponseHours: number | null
  sampleSize: number
}

interface Props {
  totalPostedReplies: number
  subscriptionTier: string
  reviews: Review[]
  now: Date
  timingSnapshot: TimingSnapshot | null
}

type InsightRow = {
  status: string
  theme: string | null
  detail: string | null
  sample_size: number
  computed_at: string
} | null

type InsightsResponse = {
  complaint: InsightRow
  strength: InsightRow
}

type InsightsState =
  | { status: 'loading' }
  | { status: 'error' }
  | { status: 'loaded'; data: InsightsResponse }

function getInsightDisplay(
  state: InsightsState,
  insight: InsightRow,
  okBadge: string
): { badge: string; body: ReactNode } {
  if (state.status === 'loading') {
    return { badge: 'Analyzing…', body: 'Analyzing your reviews…' }
  }
  if (state.status === 'error') {
    return { badge: 'Unavailable', body: 'Insights temporarily unavailable.' }
  }
  if (insight && insight.status === 'ok' && insight.theme && insight.detail) {
    return {
      badge: okBadge,
      body: (
        <>
          <span className="text-white font-medium">{insight.theme}.</span> {insight.detail}
        </>
      ),
    }
  }
  return { badge: 'Building baseline', body: 'Not enough reviews yet to detect a pattern. This updates weekly.' }
}

function AIInsightsCards() {
  const [state, setState] = useState<InsightsState>({ status: 'loading' })

  useEffect(() => {
    let cancelled = false

    fetch('/api/insights')
      .then(async (res) => {
        if (!res.ok) throw new Error('request failed')
        return (await res.json()) as InsightsResponse
      })
      .then((data) => {
        if (!cancelled) setState({ status: 'loaded', data })
      })
      .catch(() => {
        if (!cancelled) setState({ status: 'error' })
      })

    return () => {
      cancelled = true
    }
  }, [])

  const complaint = getInsightDisplay(state, state.status === 'loaded' ? state.data.complaint : null, 'Needs action')
  const strength = getInsightDisplay(state, state.status === 'loaded' ? state.data.strength : null, 'Highlight this')

  return (
    <>
      <div className="bg-white/5 border border-white/10 border-l-2 border-l-red-500/40 rounded-2xl p-5 flex items-start gap-4">
        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-red-500/10 flex items-center justify-center mt-0.5">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#f87171" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1">
            <p className="text-white text-sm font-medium">Recurring complaint detected</p>
            <span className="inline-flex items-center rounded-full bg-white/5 border border-white/10 px-2 py-0.5 text-[10px] text-gray-500">{complaint.badge}</span>
          </div>
          <p className="text-gray-600 text-sm">{complaint.body}</p>
        </div>
      </div>
      <div className="bg-white/5 border border-white/10 border-l-2 border-l-emerald-500/40 rounded-2xl p-5 flex items-start gap-4">
        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-emerald-500/10 flex items-center justify-center mt-0.5">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#34d399" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="20 6 9 17 4 12"/></svg>
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1">
            <p className="text-white text-sm font-medium">Consistent strength identified</p>
            <span className="inline-flex items-center rounded-full bg-white/5 border border-white/10 px-2 py-0.5 text-[10px] text-gray-500">{strength.badge}</span>
          </div>
          <p className="text-gray-600 text-sm">{strength.body}</p>
        </div>
      </div>
    </>
  )
}

export default function DashboardClient({ totalPostedReplies, subscriptionTier, reviews, now, timingSnapshot }: Props) {
  const currentMonthReviews = reviews.filter(
    (r) =>
      r.createdAt.getMonth() === now.getMonth() &&
      r.createdAt.getFullYear() === now.getFullYear()
  )

  const priorMonths = [1, 2].map((offset) => {
    const d = new Date(now.getFullYear(), now.getMonth() - offset, 1)
    return { month: d.getMonth(), year: d.getFullYear() }
  })
  const priorTwoMonthsReviews = reviews.filter((r) =>
    priorMonths.some(
      (m) => r.createdAt.getMonth() === m.month && r.createdAt.getFullYear() === m.year
    )
  )

  const currentCount = currentMonthReviews.length
  const currentAvg =
    currentCount > 0
      ? currentMonthReviews.reduce((sum, r) => sum + r.rating, 0) / currentCount
      : null
  const priorAvg =
    priorTwoMonthsReviews.length > 0
      ? priorTwoMonthsReviews.reduce((sum, r) => sum + r.rating, 0) / priorTwoMonthsReviews.length
      : null

  let trendBody = 'Not enough reviews this month yet to compare.'
  let trendBadge = 'Building baseline'

  if (currentCount === 0 || currentAvg === null) {
    trendBody = 'Not enough reviews this month yet to compare.'
    trendBadge = 'Building baseline'
  } else if (priorAvg === null) {
    trendBody = 'Building your first monthly comparison.'
    trendBadge = 'Building baseline'
  } else if (currentCount < 5) {
    trendBody = `Early signal: ${currentCount} ${currentCount === 1 ? 'review' : 'reviews'} this month averaging ${currentAvg.toFixed(1)}★ — building the picture.`
    trendBadge = 'Early signal'
  } else {
    const delta = Math.round((currentAvg - priorAvg) * 10) / 10
    if (delta <= -0.2) {
      trendBody = `Rating average down ${Math.abs(delta).toFixed(1)} stars this month vs the last two.`
      trendBadge = 'Watch this'
    } else if (delta >= 0.2) {
      trendBody = `Rating average up ${delta.toFixed(1)} stars this month vs the last two.`
      trendBadge = 'Looking good'
    } else {
      trendBody = 'Rating steady this month vs the last two.'
      trendBadge = 'Steady'
    }
  }

  return (
    <>
      <StatsBar reviews={reviews} now={now} />
      {subscriptionTier === 'noob' ? (
        <div className="relative mb-8 rounded-2xl overflow-hidden">
          <div className="pointer-events-none select-none blur-[2px] opacity-40">
            <RoiCards totalPostedReplies={2} />
          </div>
          <div className="absolute inset-0 flex flex-col items-center justify-center bg-black/40 backdrop-blur-[2px] rounded-2xl z-10">
            <div className="w-10 h-10 rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/20 flex items-center justify-center mb-3">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#F5B84B" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
              </svg>
            </div>
            <p className="text-white text-sm font-semibold mb-1">Your Impact — Chad only</p>
            <p className="text-gray-400 text-xs mb-4 text-center max-w-[200px]">See how Ominvo is saving you time and protecting your revenue.</p>
            <a href="/settings" className="inline-flex items-center bg-white text-black rounded-full px-5 py-2 text-sm font-medium hover:bg-gray-100 transition-colors">
              Upgrade to Chad
            </a>
          </div>
        </div>
      ) : (
        <RoiCards totalPostedReplies={totalPostedReplies} />
      )}

      {subscriptionTier === 'noob' ? (
        <div className="relative mb-8 rounded-2xl overflow-hidden">
          <div className="pointer-events-none select-none blur-[2px] opacity-60">
            <RatingTrend reviews={reviews} now={now} timingSnapshot={timingSnapshot} />
          </div>
          <div className="absolute inset-0 flex flex-col items-center justify-center bg-black/40 backdrop-blur-[2px] rounded-2xl z-10">
            <div className="w-10 h-10 rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/20 flex items-center justify-center mb-3">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#F5B84B" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
              </svg>
            </div>
            <p className="text-white text-sm font-semibold mb-1">Performance Analytics — Chad only</p>
            <p className="text-gray-400 text-xs mb-4 text-center max-w-[200px]">Rating trends, response rates, and your full performance breakdown.</p>
            <a href="/settings" className="inline-flex items-center bg-white text-black rounded-full px-5 py-2 text-sm font-medium hover:bg-gray-100 transition-colors">
              Upgrade to Chad
            </a>
          </div>
        </div>
      ) : (
        <RatingTrend reviews={reviews} now={now} timingSnapshot={timingSnapshot} />
      )}

      {/* AI Insights */}
      {subscriptionTier === 'noob' ? (
        <div className="relative mb-8 rounded-2xl overflow-hidden">
          <div className="pointer-events-none select-none blur-[2px] opacity-60">
            <div className="mb-8">
              <div className="mb-5 pl-3 border-l-2 border-[#F5B84B]/40">
                <h2 className="text-white text-xl font-semibold">AI Insights</h2>
                <p className="text-gray-500 text-xs mt-0.5">Pattern detection across your reviews</p>
              </div>
              <div className="grid grid-cols-1 gap-3">
                <div className="bg-white/5 border border-white/10 border-l-2 border-l-red-500/40 rounded-2xl p-5 flex items-start gap-4">
                  <div className="flex-shrink-0 w-8 h-8 rounded-full bg-red-500/10 flex items-center justify-center mt-0.5">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#f87171" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-white text-sm font-medium mb-1">Recurring complaint detected</p>
                    <p className="text-gray-600 text-sm">Customers mention wait times in 3 of your last 5 negative reviews.</p>
                  </div>
                </div>
                <div className="bg-white/5 border border-white/10 border-l-2 border-l-emerald-500/40 rounded-2xl p-5 flex items-start gap-4">
                  <div className="flex-shrink-0 w-8 h-8 rounded-full bg-emerald-500/10 flex items-center justify-center mt-0.5">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#34d399" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="20 6 9 17 4 12"/></svg>
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-white text-sm font-medium mb-1">Consistent strength identified</p>
                    <p className="text-gray-600 text-sm">Staff friendliness mentioned positively in 8 of your last 10 reviews.</p>
                  </div>
                </div>
                <div className="bg-white/5 border border-white/10 border-l-2 border-l-[#F5B84B]/40 rounded-2xl p-5 flex items-start gap-4">
                  <div className="flex-shrink-0 w-8 h-8 rounded-full bg-[#F5B84B]/10 flex items-center justify-center mt-0.5">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#F5B84B" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-white text-sm font-medium mb-1">Trend to monitor</p>
                    <p className="text-gray-600 text-sm">Rating average dropped 0.4 stars over the last 30 days.</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
          <div className="absolute inset-0 flex flex-col items-center justify-center bg-black/40 backdrop-blur-[2px] rounded-2xl z-10">
            <div className="w-10 h-10 rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/20 flex items-center justify-center mb-3">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#F5B84B" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
              </svg>
            </div>
            <p className="text-white text-sm font-semibold mb-1">AI Insights — Chad only</p>
            <p className="text-gray-400 text-xs mb-4 text-center max-w-[200px]">Automatic pattern detection across all your reviews.</p>
            <a href="/settings" className="inline-flex items-center bg-white text-black rounded-full px-5 py-2 text-sm font-medium hover:bg-gray-100 transition-colors">
              Upgrade to Chad
            </a>
          </div>
        </div>
      ) : (
        <div className="mb-8">
          <div className="mb-5 pl-3 border-l-2 border-[#F5B84B]/40">
            <h2 className="text-white text-xl font-semibold">AI Insights</h2>
            <p className="text-gray-500 text-xs mt-0.5">Pattern detection across your reviews</p>
          </div>
          <div className="grid grid-cols-1 gap-3">
            <AIInsightsCards />
            <div className="bg-white/5 border border-white/10 border-l-2 border-l-[#F5B84B]/40 rounded-2xl p-5 flex items-start gap-4">
              <div className="flex-shrink-0 w-8 h-8 rounded-full bg-[#F5B84B]/10 flex items-center justify-center mt-0.5">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#F5B84B" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1">
                  <p className="text-white text-sm font-medium">Trend to monitor</p>
                  <span className="inline-flex items-center rounded-full bg-white/5 border border-white/10 px-2 py-0.5 text-[10px] text-gray-500">{trendBadge}</span>
                </div>
                <p className="text-gray-600 text-sm">{trendBody}</p>
              </div>
            </div>
          </div>
        </div>
      )}

      <div className="w-full h-px bg-gradient-to-r from-transparent via-[#F5B84B]/40 to-transparent my-6" />

      {/* Competitor Tracking */}
      {subscriptionTier === 'gigachad' ? (
        <CompetitorPanel />
      ) : (
        <div className="relative mb-8 rounded-2xl overflow-hidden">
          <div className="pointer-events-none select-none blur-[2px] opacity-40">
            <div className="mb-8">
              <div className="mb-5 pl-3 border-l-2 border-[#F5B84B]/40">
                <h2 className="text-white text-xl font-semibold">Competitor Tracking</h2>
                <p className="text-gray-500 text-xs mt-0.5">How you stack up against nearby businesses</p>
              </div>
              <div className="grid grid-cols-1 gap-3">
                <div className="bg-white/5 border border-white/10 rounded-2xl p-5 flex items-center justify-between">
                  <span className="text-white text-sm">Bella&apos;s Salon</span>
                  <div className="flex items-center gap-3">
                    <span className="text-gray-400 text-sm">4.2 ★</span>
                    <span className="text-gray-500 text-xs">89 reviews</span>
                  </div>
                </div>
                <div className="bg-white/5 border border-white/10 rounded-2xl p-5 flex items-center justify-between">
                  <span className="text-white text-sm">The Style Co</span>
                  <div className="flex items-center gap-3">
                    <span className="text-gray-400 text-sm">3.8 ★</span>
                    <span className="text-gray-500 text-xs">42 reviews</span>
                  </div>
                </div>
                <div className="bg-white/5 border border-white/10 rounded-2xl p-5 flex items-center justify-between">
                  <span className="text-white text-sm">Luxe Cuts</span>
                  <div className="flex items-center gap-3">
                    <span className="text-gray-400 text-sm">4.5 ★</span>
                    <span className="text-gray-500 text-xs">127 reviews</span>
                  </div>
                </div>
                <div className="bg-white/5 border border-white/10 rounded-2xl p-5">
                  <p className="text-gray-400 text-sm">Your avg: 3.6 ★ vs area avg: 4.2 ★</p>
                </div>
              </div>
            </div>
          </div>
          <div className="absolute inset-0 flex flex-col items-center justify-center bg-black/40 backdrop-blur-[2px] rounded-2xl z-10">
            <div className="w-10 h-10 rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/20 flex items-center justify-center mb-3">
              <Lock className="w-5 h-5 text-gray-400" />
            </div>
            <p className="text-white text-sm font-semibold mb-1">GigaChad feature</p>
            <p className="text-gray-400 text-xs mb-4 text-center max-w-[200px]">See how you compare to competitors in your area.</p>
            <Link href="/settings" className="inline-flex items-center bg-white text-black rounded-full px-5 py-2 text-sm font-medium hover:bg-gray-100 transition-colors">
              Upgrade to GigaChad
            </Link>
          </div>
        </div>
      )}
    </>
  )
}
