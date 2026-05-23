import type { Review } from '@/types/reviews'

export function formatTimeAgo(date: Date, now: Date): string {
  const diffMs = now.getTime() - date.getTime()
  const minutes = Math.floor(diffMs / 60000)
  const hours = Math.floor(diffMs / 3600000)
  const days = Math.floor(diffMs / 86400000)
  const weeks = Math.floor(days / 7)
  const months = Math.floor(days / 30)

  if (months >= 1) return months === 1 ? '1 month ago' : `${months} months ago`
  if (weeks >= 1) return weeks === 1 ? '1 week ago' : `${weeks} weeks ago`
  if (days >= 1) return days === 1 ? '1 day ago' : `${days} days ago`
  if (hours >= 1) return hours === 1 ? '1 hour ago' : `${hours} hours ago`
  if (minutes >= 1) return minutes === 1 ? '1 minute ago' : `${minutes} minutes ago`
  return 'just now'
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

function formatTimer(ms: number): string {
  const totalMinutes = Math.floor(ms / 60000)
  const hours = Math.floor(totalMinutes / 60)
  const minutes = totalMinutes % 60
  return `${hours}h ${minutes}m left`
}

interface Props {
  reviews: Review[]
  now: Date
}

export default function StatsBar({ reviews, now }: Props) {
  const thisMonthCount = reviews.filter(
    (r) =>
      r.createdAt.getMonth() === now.getMonth() &&
      r.createdAt.getFullYear() === now.getFullYear()
  ).length

  const lastReview =
    reviews.length > 0
      ? reviews.reduce((a, b) => (a.createdAt > b.createdAt ? a : b))
      : null

  const unanswered = reviews.filter((r) => !r.replied)
  const oldestUnanswered =
    unanswered.length > 0
      ? unanswered.reduce((a, b) => (a.createdAt < b.createdAt ? a : b))
      : null

  const msRemaining = oldestUnanswered
    ? oldestUnanswered.createdAt.getTime() + 4 * 3600000 - now.getTime()
    : null

  const avg =
    reviews.length > 0
      ? reviews.reduce((sum, r) => sum + r.rating, 0) / reviews.length
      : null

  const thisMonthReviews = reviews.filter(
    (r) =>
      r.createdAt.getMonth() === now.getMonth() &&
      r.createdAt.getFullYear() === now.getFullYear()
  )
  const prevMonthDate = new Date(now.getFullYear(), now.getMonth() - 1, 1)
  const lastMonthReviews = reviews.filter(
    (r) =>
      r.createdAt.getMonth() === prevMonthDate.getMonth() &&
      r.createdAt.getFullYear() === prevMonthDate.getFullYear()
  )

  const thisMonthAvg =
    thisMonthReviews.length > 0
      ? thisMonthReviews.reduce((sum, r) => sum + r.rating, 0) / thisMonthReviews.length
      : null
  const lastMonthAvg =
    lastMonthReviews.length > 0
      ? lastMonthReviews.reduce((sum, r) => sum + r.rating, 0) / lastMonthReviews.length
      : null

  let deltaText = 'Building baseline'
  let deltaClass = 'text-gray-500'
  if (thisMonthAvg !== null && lastMonthAvg !== null) {
    const delta = Math.round((thisMonthAvg - lastMonthAvg) * 10) / 10
    if (delta > 0) {
      deltaText = `↑ +${delta.toFixed(1)} vs last month`
      deltaClass = 'text-green-400'
    } else if (delta < 0) {
      deltaText = `↓ ${Math.abs(delta).toFixed(1)} vs last month`
      deltaClass = 'text-red-400'
    } else {
      deltaText = '— No change vs last month'
      deltaClass = 'text-gray-500'
    }
  }

  const cardShell = 'bg-white/5 border border-white/10 rounded-2xl px-6 py-5'
  const cardLabel = 'text-[11px] uppercase tracking-widest text-gray-500 mb-3'
  const cardNumber = 'font-semibold text-white text-[2.25rem] leading-none'

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">

      {/* Card 1: Total Reviews */}
      <div className={cardShell}>
        <p className={cardLabel}>Total Reviews</p>
        <p className={cardNumber}>{reviews.length}</p>
        <p className={`text-xs mt-2 ${thisMonthCount > 0 ? 'text-emerald-400' : 'text-gray-500'}`}>
          {thisMonthCount > 0 ? `↑ ${thisMonthCount} this month` : 'No new reviews this month'}
        </p>
      </div>

      {/* Card 2: Last Review */}
      <div className={cardShell}>
        <p className={cardLabel}>Last Review</p>
        {lastReview ? (
          <div className="flex flex-col gap-2">
            <span className="rounded-full bg-white/5 border border-white/10 px-2 py-0.5 text-[11px] text-gray-400 w-fit">
              Google
            </span>
            <StarRating rating={lastReview.rating} />
            <span className="text-[11px] text-gray-500">{formatTimeAgo(lastReview.createdAt, now)}</span>
          </div>
        ) : (
          <>
            <p className={cardNumber}>—</p>
            <p className="text-xs text-gray-500 mt-2">No reviews yet</p>
          </>
        )}
      </div>

      {/* Card 3: Response Timer */}
      <div className={cardShell}>
        <p className={cardLabel}>Response Timer</p>
        {!oldestUnanswered ? (
          <>
            <p className={cardNumber}>—</p>
            <span className="inline-flex items-center rounded-full bg-emerald-500/10 border border-emerald-500/20 px-2.5 py-1 text-[11px] text-emerald-400 mt-2 w-fit">
              All caught up
            </span>
          </>
        ) : msRemaining !== null && msRemaining > 0 ? (
          <div className="flex flex-col gap-2 mt-1">
            <span className="inline-flex items-center rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/30 text-[#F5B84B] px-2.5 py-1 text-[11px] font-medium w-fit">
              {formatTimer(msRemaining)}
            </span>
            <p className="text-[11px] text-gray-500">
              On {oldestUnanswered.name.split(' ')[0]}&apos;s review
            </p>
          </div>
        ) : (
          <div className="flex flex-col gap-2 mt-1">
            <span className="inline-flex items-center rounded-full bg-red-500/10 border border-red-500/20 text-red-400 px-2.5 py-1 text-[11px] font-medium w-fit">
              Overdue
            </span>
            <p className="text-[11px] text-gray-500">
              On {oldestUnanswered.name.split(' ')[0]}&apos;s review
            </p>
          </div>
        )}
      </div>

      {/* Card 4: Average Rating */}
      <div className={cardShell}>
        <p className={cardLabel}>Average Rating</p>
        {avg !== null ? (
          <>
            <div className="flex items-end gap-2.5">
              <p className={cardNumber}>{avg.toFixed(1)}</p>
              <svg
                width="22"
                height="22"
                viewBox="0 0 24 24"
                fill="#EF9F27"
                stroke="#EF9F27"
                strokeWidth="0.5"
                className="mb-1"
              >
                <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" />
              </svg>
            </div>
            <p className={`text-xs mt-2 ${deltaClass}`}>{deltaText}</p>
          </>
        ) : (
          <>
            <p className={cardNumber}>—</p>
            <p className="text-xs text-gray-500 mt-2">No reviews yet</p>
          </>
        )}
      </div>

    </div>
  )
}
