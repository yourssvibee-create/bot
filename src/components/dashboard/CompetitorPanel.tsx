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

type TrendPoint = { date: string; avgRating: number }

type Velocity = { perWeek: number | null; snapshotCount: number; since: string | null }

type TrendData = {
  points: TrendPoint[]
  selfRating: number | null
  velocities: Record<string, Velocity>
}

function formatPerWeek(n: number): string {
  return Number.isInteger(n) ? String(n) : n.toFixed(1)
}

type TrendState =
  | { status: 'loading' }
  | { status: 'error' }
  | { status: 'loaded'; data: TrendData }

const cardClass = 'bg-white/5 border border-white/10 rounded-2xl p-5'

function formatShortDate(dateStr: string): string {
  return new Date(dateStr).toLocaleDateString('en-US', { month: 'short', day: 'numeric', timeZone: 'UTC' })
}

function TrendSection({ trendState }: { trendState: TrendState }) {
  if (trendState.status === 'loading') {
    return (
      <div className="mt-4 pt-3 border-t border-white/5">
        <p className="text-white text-sm font-medium mb-2">Rating trend</p>
        <p className="text-gray-500 text-xs">Loading trend…</p>
      </div>
    )
  }

  if (trendState.status === 'error') {
    return (
      <div className="mt-4 pt-3 border-t border-white/5">
        <p className="text-white text-sm font-medium mb-2">Rating trend</p>
        <p className="text-gray-500 text-xs">Trend unavailable.</p>
      </div>
    )
  }

  const { points, selfRating } = trendState.data

  const W = 480, H = 200, LP = 40, RP = 16, TP = 20, BP = 40
  const CW = W - LP - RP
  const CH = H - TP - BP
  const yPos = (rating: number) => TP + ((5 - rating) / 4) * CH

  const firstDate = points.length > 0 ? new Date(points[0].date).getTime() : 0
  const lastDate = points.length > 0 ? new Date(points[points.length - 1].date).getTime() : 0
  const dateRange = lastDate - firstDate

  const xPos = (date: string) => {
    if (points.length === 1 || dateRange === 0) return LP
    return LP + ((new Date(date).getTime() - firstDate) / dateRange) * CW
  }

  const chartPoints = points.map((p) => ({ x: xPos(p.date), y: yPos(p.avgRating) }))
  const linePoints = chartPoints.map((p) => `${p.x},${p.y}`).join(' ')
  const areaPath = chartPoints.length >= 2
    ? `M${chartPoints[0].x},${chartPoints[0].y} ${chartPoints.slice(1).map((p) => `L${p.x},${p.y}`).join(' ')} L${chartPoints[chartPoints.length - 1].x},${TP + CH} L${chartPoints[0].x},${TP + CH} Z`
    : ''

  return (
    <div className="mt-4 pt-3 border-t border-white/5">
      <p className="text-white text-sm font-medium mb-2">Rating trend</p>

      {points.length === 0 && (
        <p className="text-gray-500 text-xs mb-2">
          Trend builds weekly. Check back after your competitors have been tracked for a couple of weeks.
        </p>
      )}
      {points.length === 1 && (
        <p className="text-gray-500 text-xs mb-2">1 week tracked so far.</p>
      )}

      <svg viewBox={`0 0 ${W} ${H}`} width="100%" className="overflow-visible">
        <defs>
          <linearGradient id="competitorTrendFill" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#F5B84B" stopOpacity="0.15" />
            <stop offset="100%" stopColor="#F5B84B" stopOpacity="0" />
          </linearGradient>
        </defs>
        {[5, 4, 3, 2, 1].map((r) => (
          <line key={r} x1={LP} y1={yPos(r)} x2={LP + CW} y2={yPos(r)} stroke="white" strokeOpacity="0.06" strokeWidth="1" />
        ))}
        <text x={LP - 8} y={yPos(5) + 4} textAnchor="end" fill="#6b7280" fontSize="11">5★</text>
        <text x={LP - 8} y={yPos(3) + 4} textAnchor="end" fill="#6b7280" fontSize="11">3★</text>
        <text x={LP - 8} y={yPos(1) + 4} textAnchor="end" fill="#6b7280" fontSize="11">1★</text>

        {points.length > 0 && (
          <text x={LP} y={H - 8} textAnchor="middle" fill="#6b7280" fontSize="10">{formatShortDate(points[0].date)}</text>
        )}
        {points.length > 1 && (
          <text x={LP + CW} y={H - 8} textAnchor="middle" fill="#6b7280" fontSize="10">{formatShortDate(points[points.length - 1].date)}</text>
        )}

        {selfRating !== null && (
          <>
            <line
              x1={LP}
              y1={yPos(selfRating)}
              x2={LP + CW}
              y2={yPos(selfRating)}
              stroke="#ffffff"
              strokeOpacity="0.5"
              strokeWidth="1.5"
              strokeDasharray="4 4"
            />
            <text x={LP + CW} y={yPos(selfRating) - 4} textAnchor="end" fill="#9ca3af" fontSize="10">You</text>
          </>
        )}

        {chartPoints.length >= 2 && <path d={areaPath} fill="url(#competitorTrendFill)" />}
        {chartPoints.length >= 2 && (
          <polyline
            points={linePoints}
            fill="none"
            stroke="#F5B84B"
            strokeWidth="2.5"
            strokeLinejoin="round"
            strokeLinecap="round"
          />
        )}
        {chartPoints.map((p, i) => (
          <circle key={i} cx={p.x} cy={p.y} r="4" fill="#F5B84B" stroke="#0A0A0A" strokeWidth="2" />
        ))}
      </svg>

      <div className="flex items-center gap-4 mt-2">
        <span className="inline-flex items-center gap-1.5 text-gray-500 text-[10px]">
          <span className="w-2.5 h-0.5 rounded-full" style={{ backgroundColor: '#F5B84B' }} />
          Competitor average
        </span>
        {selfRating !== null && (
          <span className="inline-flex items-center gap-1.5 text-gray-500 text-[10px]">
            <span className="w-2.5 h-0.5 border-t border-dashed border-white/50" />
            You (current)
          </span>
        )}
      </div>
    </div>
  )
}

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
  const [trendState, setTrendState] = useState<TrendState>({ status: 'loading' })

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

  useEffect(() => {
    let cancelled = false

    fetch('/api/competitors/trend')
      .then(async (res) => {
        if (!res.ok) throw new Error('request failed')
        return (await res.json()) as TrendData
      })
      .then((data) => {
        if (!cancelled) setTrendState({ status: 'loaded', data })
      })
      .catch(() => {
        if (!cancelled) setTrendState({ status: 'error' })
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
          const velocity = !isSelf && trendState.status === 'loaded'
            ? trendState.data.velocities[(row as Competitor).id]
            : undefined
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
                {!isSelf && velocity && (
                  <span className="text-gray-500 text-xs">
                    {velocity.perWeek !== null ? `+${formatPerWeek(velocity.perWeek)}/wk` : 'tracking started'}
                  </span>
                )}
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
        <p className="text-gray-600 text-[10px] mt-3">
          Review growth is measured from weekly snapshots — new competitors show a rate once they&apos;ve been tracked for two weeks.
        </p>
        <TrendSection trendState={trendState} />
      </div>
    </div>
  )
}
