'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'

type PlaceDetail = {
  placeId: string
  name: string | null
  rating: number | null
  reviewCount: number | null
}

type Competitor = PlaceDetail & { id: string }

type CompetitorsResponse = {
  competitors: Competitor[]
  self: PlaceDetail | null
}

type State =
  | { status: 'loading' }
  | { status: 'error' }
  | { status: 'loaded'; data: CompetitorsResponse }

const cardClass = 'bg-white/5 border border-white/10 rounded-2xl p-5'

function Header() {
  return (
    <div className="mb-5 pl-3 border-l-2 border-[#F5B84B]/40">
      <h2 className="text-white text-xl font-semibold">Competitor Tracking</h2>
      <p className="text-gray-500 text-xs mt-0.5">How you stack up against nearby businesses</p>
    </div>
  )
}

export default function CompetitorPanel() {
  const [state, setState] = useState<State>({ status: 'loading' })

  useEffect(() => {
    let cancelled = false

    fetch('/api/competitors')
      .then(async (res) => {
        if (!res.ok) throw new Error('request failed')
        return (await res.json()) as CompetitorsResponse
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

  if (state.status === 'loading') {
    return (
      <div className="mb-8">
        <Header />
        <div className={cardClass}>
          <p className="text-gray-500 text-sm">Loading competitors…</p>
        </div>
      </div>
    )
  }

  if (state.status === 'error') {
    return (
      <div className="mb-8">
        <Header />
        <div className={cardClass}>
          <p className="text-gray-400 text-sm">Couldn&apos;t load competitor data. Refresh to try again.</p>
        </div>
      </div>
    )
  }

  const { competitors, self } = state.data

  if (competitors.length === 0) {
    return (
      <div className="mb-8">
        <Header />
        <div className={cardClass}>
          <p className="text-gray-400 text-sm">No competitors added yet.</p>
          <p className="text-gray-500 text-xs mt-1">
            Add nearby businesses in Settings to see how your rating compares.
          </p>
          <Link
            href="/settings"
            className="inline-flex items-center mt-4 border border-[#F5B84B]/40 text-[#F5B84B] rounded-full px-4 py-1.5 text-xs font-medium hover:bg-[#F5B84B]/10 transition-colors"
          >
            Add competitors
          </Link>
        </div>
      </div>
    )
  }

  const sortedCompetitors = [...competitors].sort((a, b) => {
    if (a.rating === null && b.rating === null) return 0
    if (a.rating === null) return 1
    if (b.rating === null) return -1
    return b.rating - a.rating
  })

  const rows: (Competitor | PlaceDetail)[] = self
    ? [self, ...sortedCompetitors]
    : sortedCompetitors

  const ratedCompetitors = competitors.filter((c) => c.rating !== null)
  const showSummary = self !== null && self.rating !== null && ratedCompetitors.length > 0
  const areaAverage = showSummary
    ? (ratedCompetitors.reduce((sum, c) => sum + (c.rating as number), 0) / ratedCompetitors.length).toFixed(1)
    : null

  return (
    <div className="mb-8">
      <Header />
      <div className={cardClass}>
        {rows.map((row, i) => {
          const isSelf = self !== null && row.placeId === self.placeId
          return (
            <div
              key={isSelf ? 'self' : (row as Competitor).id}
              className={`flex items-center justify-between py-2 ${
                i < rows.length - 1 ? 'border-b border-white/5' : ''
              } ${isSelf ? 'pl-2 border-l-2 border-[#F5B84B]/40' : ''}`}
            >
              <span className="text-white text-sm">
                {isSelf && (
                  <span className="mr-2 inline-flex items-center rounded-full bg-[#F5B84B]/15 text-[#F5B84B] text-[10px] font-semibold px-2 py-0.5">
                    You
                  </span>
                )}
                {row.name ?? 'Unknown place'}
              </span>
              <div className="flex items-center gap-3">
                <span className="text-gray-300 text-sm">
                  {row.rating !== null ? `${row.rating.toFixed(1)} ★` : '—'}
                </span>
                <span className="text-gray-500 text-xs">
                  {row.reviewCount !== null ? `${row.reviewCount} reviews` : '—'}
                </span>
              </div>
            </div>
          )
        })}
        {showSummary && (
          <p className="text-gray-400 text-xs mt-4 pt-3 border-t border-white/5">
            Your rating: {(self as PlaceDetail).rating!.toFixed(1)} ★ · Area average: {areaAverage} ★
          </p>
        )}
        <p className="text-gray-600 text-[10px] mt-3">Ratings from Google. Updated live.</p>
      </div>
    </div>
  )
}
