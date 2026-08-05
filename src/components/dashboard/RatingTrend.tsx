import type { Review } from '@/types/reviews'

interface TimingSnapshot {
  peakReviewHour: number | null
  avgResponseHours: number | null
  sampleSize: number
}

interface Props {
  reviews: Review[]
  now: Date
  timingSnapshot: TimingSnapshot | null
}

function formatPeakHour(hour: number): string {
  const period = hour < 12 ? 'AM' : 'PM'
  const displayHour = hour % 12 === 0 ? 12 : hour % 12
  return `${displayHour} ${period}`
}

function formatResponseHours(hours: number): string {
  const rounded = Math.round(hours)
  return rounded < 1 ? '<1 hr' : `${rounded} hr${rounded === 1 ? '' : 's'}`
}

export default function RatingTrend({ reviews, now, timingSnapshot }: Props) {
  const DAY = 86400000

  // Stats computations
  const thisMonthStart = new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), 1))
  const lastMonthStart = new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth() - 1, 1))
  const thisMonth = reviews.filter(r => r.createdAt >= thisMonthStart).length
  const lastMonth = reviews.filter(r => r.createdAt >= lastMonthStart && r.createdAt < thisMonthStart).length
  const velocityDelta = thisMonth - lastMonth

  const dayCounts = reviews.reduce((acc, r) => {
    const day = r.createdAt.toLocaleDateString('en-US', { weekday: 'long', timeZone: 'UTC' })
    acc[day] = (acc[day] || 0) + 1
    return acc
  }, {} as Record<string, number>)
  const maxCount = Math.max(...Object.values(dayCounts), 0)
  const busiestDay = maxCount > 1
    ? Object.entries(dayCounts).sort((a, b) => b[1] - a[1])[0][0]
    : null

  const replied = reviews.filter(r => r.replied).length
  const responseRate = reviews.length > 0 ? Math.round((replied / reviews.length) * 100) : 0
  const aboveAvg = responseRate > 40

  const thisMonthReviews = reviews.filter(r => r.createdAt >= thisMonthStart)
  const avgRatingThisMonth = thisMonthReviews.length > 0
    ? (thisMonthReviews.reduce((sum, r) => sum + r.rating, 0) / thisMonthReviews.length).toFixed(1)
    : null

  // Line chart computations
  const thirtyDaysAgo = new Date(now.getTime() - 30 * DAY)
  const recentReviews = reviews
    .filter(r => r.createdAt >= thirtyDaysAgo)
    .sort((a, b) => a.createdAt.getTime() - b.createdAt.getTime())

  const W = 480, H = 200, LP = 40, RP = 16, TP = 20, BP = 40
  const CW = W - LP - RP
  const CH = H - TP - BP

  const xPos = (r: Review) => LP + ((30 - (now.getTime() - r.createdAt.getTime()) / DAY) / 30) * CW
  const yPos = (rating: number) => TP + ((5 - rating) / 4) * CH

  const points = recentReviews.map(r => ({ x: xPos(r), y: yPos(r.rating) }))
  const linePoints = points.map(p => `${p.x},${p.y}`).join(' ')
  const areaPath = points.length >= 2
    ? `M${points[0].x},${points[0].y} ${points.slice(1).map(p => `L${p.x},${p.y}`).join(' ')} L${points[points.length - 1].x},${TP + CH} L${points[0].x},${TP + CH} Z`
    : ''

  return (
    <div className="mb-8">
      <div className="mb-5 pl-3 border-l-2 border-[#F5B84B]/40">
        <h2 className="text-white text-xl font-semibold">Performance</h2>
        <p className="text-gray-500 text-xs mt-0.5">Last 30 days</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">

        {/* ── Line chart — col 1-2, row 1 ── */}
        <div className="lg:col-start-1 lg:col-span-2 lg:row-start-1 bg-white/5 border border-white/10 rounded-2xl p-5">
          <div className="mb-4">
            <p className="text-[11px] uppercase tracking-widest text-gray-500">Rating Trend</p>
            <p className="text-white text-base font-semibold mt-1">Your ratings over time</p>
          </div>
          {recentReviews.length === 0 ? (
            <div className="flex items-center justify-center h-[160px]">
              <p className="text-gray-500 text-sm">No reviews in the last 30 days</p>
            </div>
          ) : (
            <svg viewBox={`0 0 ${W} ${H}`} width="100%" className="overflow-visible">
              <defs>
                <linearGradient id="goldFill" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#F5B84B" stopOpacity="0.15" />
                  <stop offset="100%" stopColor="#F5B84B" stopOpacity="0" />
                </linearGradient>
              </defs>
              {[5, 4, 3, 2, 1].map(r => (
                <line key={r} x1={LP} y1={yPos(r)} x2={LP + CW} y2={yPos(r)} stroke="white" strokeOpacity="0.06" strokeWidth="1" />
              ))}
              <text x={LP - 8} y={yPos(5) + 4} textAnchor="end" fill="#6b7280" fontSize="11">5★</text>
              <text x={LP - 8} y={yPos(3) + 4} textAnchor="end" fill="#6b7280" fontSize="11">3★</text>
              <text x={LP - 8} y={yPos(1) + 4} textAnchor="end" fill="#6b7280" fontSize="11">1★</text>
              <text x={LP} y={H - 8} textAnchor="middle" fill="#6b7280" fontSize="11">30d ago</text>
              <text x={LP + CW} y={H - 8} textAnchor="middle" fill="#6b7280" fontSize="11">Today</text>
              {points.length >= 2 && <path d={areaPath} fill="url(#goldFill)" />}
              {points.length >= 2 && (
                <polyline points={linePoints} fill="none" stroke="#F5B84B" strokeWidth="2" strokeLinejoin="round" strokeLinecap="round" />
              )}
              {points.map((p, i) => (
                <circle key={i} cx={p.x} cy={p.y} r="4" fill="#F5B84B" stroke="#0A0A0A" strokeWidth="2" />
              ))}
            </svg>
          )}
        </div>

        {/* ── Stats card — col 3, rows 1+2 ── */}
        <div className="lg:col-start-3 lg:row-start-1 lg:row-span-2 bg-white/5 border border-white/10 rounded-2xl overflow-hidden">
          <div className="px-5 py-4">
            <p className="text-[11px] uppercase tracking-widest text-gray-500 mb-2">Review Velocity</p>
            <p className="text-white font-semibold text-2xl leading-none">
              {thisMonth} <span className="text-gray-500 text-sm font-normal">this month</span>
            </p>
            {velocityDelta > 0 && <p className="text-emerald-400 text-xs mt-1.5">↑ +{velocityDelta} vs last month</p>}
            {velocityDelta < 0 && <p className="text-red-400 text-xs mt-1.5">↓ {Math.abs(velocityDelta)} vs last month</p>}
            {velocityDelta === 0 && <p className="text-gray-500 text-xs mt-1.5">— same as last month</p>}
          </div>
          <div className="px-5 py-4 border-t border-white/[0.08]">
            <p className="text-[11px] uppercase tracking-widest text-gray-500 mb-2">Busiest Day</p>
            {busiestDay ? (
              <p className="text-white font-semibold text-2xl leading-none">{busiestDay}</p>
            ) : (
              <>
                <p className="text-gray-600 font-semibold text-2xl leading-none">—</p>
                <p className="text-gray-500 text-xs mt-1.5">Not enough data yet</p>
              </>
            )}
          </div>
          <div className="px-5 py-4 border-t border-white/[0.08]">
            <p className="text-[11px] uppercase tracking-widest text-gray-500 mb-2">Response Rate</p>
            <div className="flex items-end gap-2">
              <p className="text-white font-semibold text-2xl leading-none">
                {reviews.length > 0 ? `${responseRate}%` : '—'}
              </p>
              {reviews.length > 0 && (
                <span className={`mb-0.5 inline-flex items-center rounded-full px-2 py-0.5 text-[11px] font-medium ${
                  aboveAvg
                    ? 'bg-emerald-500/10 border border-emerald-500/20 text-emerald-400'
                    : 'bg-red-500/10 border border-red-500/20 text-red-400'
                }`}>
                  {aboveAvg ? 'Above avg' : 'Below avg'}
                </span>
              )}
            </div>
            <p className="text-gray-500 text-xs mt-1.5">vs ~35% typical</p>
          </div>
          <div className="px-5 py-4 border-t border-white/[0.08]">
            <p className="text-[11px] uppercase tracking-widest text-gray-500 mb-2">Total Replied</p>
            <p className="text-white font-semibold text-2xl leading-none">
              {replied} <span className="text-gray-500 text-sm font-normal">of {reviews.length}</span>
            </p>
          </div>
          <div className="px-5 py-4 border-t border-white/[0.08]">
            <p className="text-[11px] uppercase tracking-widest text-gray-500 mb-2">Avg Rating This Month</p>
            {avgRatingThisMonth ? (
              <p className="text-white font-semibold text-2xl leading-none">
                {avgRatingThisMonth} <span className="text-gray-500 text-sm font-normal">★</span>
              </p>
            ) : (
              <>
                <p className="text-gray-600 font-semibold text-2xl leading-none">—</p>
                <p className="text-gray-500 text-xs mt-1.5">No reviews this month</p>
              </>
            )}
          </div>
          <div className="px-5 py-4 border-t border-white/[0.08]">
            <p className="text-[11px] uppercase tracking-widest text-gray-500 mb-2">Avg Response Time</p>
            {timingSnapshot?.avgResponseHours != null ? (
              <>
                <p className="text-white font-semibold text-2xl leading-none">~{formatResponseHours(timingSnapshot.avgResponseHours)}</p>
                <p className="text-gray-500 text-xs mt-1.5">Weekly snapshot</p>
              </>
            ) : (
              <>
                <p className="text-gray-600 font-semibold text-2xl leading-none">—</p>
                <p className="text-gray-500 text-xs mt-1.5">Building — needs a week of reviews</p>
              </>
            )}
          </div>
          <div className="px-5 py-4 border-t border-white/[0.08]">
            <p className="text-[11px] uppercase tracking-widest text-gray-500 mb-2">Peak Review Hour</p>
            {timingSnapshot?.peakReviewHour != null ? (
              <>
                <p className="text-white font-semibold text-2xl leading-none">~{formatPeakHour(timingSnapshot.peakReviewHour)}</p>
                <p className="text-gray-500 text-xs mt-1.5">UTC · weekly snapshot</p>
              </>
            ) : (
              <>
                <p className="text-gray-600 font-semibold text-2xl leading-none">—</p>
                <p className="text-gray-500 text-xs mt-1.5">Building — needs a week of reviews</p>
              </>
            )}
          </div>
        </div>

        {/* ── Donut card — col 1-2, row 2 ── */}
        <div className="lg:col-start-1 lg:col-span-2 lg:row-start-2 bg-white/5 border border-white/10 rounded-2xl p-5">
          <div className="mb-5">
            <p className="text-[11px] uppercase tracking-widest text-gray-500">Review Sources</p>
            <p className="text-white text-base font-semibold mt-1">Where your reviews come from</p>
          </div>
          <div className="flex items-center gap-8">
            <div className="relative w-[180px] h-[180px] flex-shrink-0">
              <svg viewBox="0 0 200 200" width="180" height="180">
                <circle cx="100" cy="100" r="75" fill="none" stroke="rgba(255,255,255,0.04)" strokeWidth="22" />
                <circle cx="100" cy="100" r="75" fill="none" stroke="#F5B84B" strokeWidth="22" strokeDasharray="344.43 126.81" strokeDashoffset="0" strokeLinecap="round" transform="rotate(-90 100 100)" />
                <circle cx="100" cy="100" r="75" fill="none" stroke="rgba(255,255,255,0.10)" strokeWidth="22" strokeDasharray="68.89 402.35" strokeDashoffset="-348.43" strokeLinecap="round" transform="rotate(-90 100 100)" />
                <circle cx="100" cy="100" r="75" fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth="22" strokeDasharray="45.92 425.32" strokeDashoffset="-421.32" strokeLinecap="round" transform="rotate(-90 100 100)" />
              </svg>
              <div className="absolute inset-0 flex flex-col items-center justify-center gap-0.5">
                <span className="text-white font-bold text-2xl leading-none">{reviews.length}</span>
                <span className="text-gray-500 text-[11px] uppercase tracking-widest">Reviews</span>
              </div>
            </div>
            <div className="flex-1 space-y-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2.5">
                  <span className="w-3 h-3 rounded-full bg-[#F5B84B] flex-shrink-0" />
                  <span className="text-white text-[15px]">Google</span>
                </div>
                <span className="text-white text-base font-bold">{reviews.length}</span>
              </div>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2.5">
                  <span className="w-3 h-3 rounded-full bg-white/15 flex-shrink-0" />
                  <span className="text-gray-500 text-[15px]">Facebook</span>
                </div>
                <span className="text-[11px] text-gray-600 border border-white/10 rounded-full px-2 py-0.5">Soon</span>
              </div>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2.5">
                  <span className="w-3 h-3 rounded-full bg-white/10 flex-shrink-0" />
                  <span className="text-gray-500 text-[15px]">Trustpilot</span>
                </div>
                <span className="text-[11px] text-gray-600 border border-white/10 rounded-full px-2 py-0.5">Soon</span>
              </div>
            </div>
          </div>
        </div>

      </div>
    </div>
  )
}
