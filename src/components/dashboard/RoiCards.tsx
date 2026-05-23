interface Props {
  totalPostedReplies: number
}

function formatTimeSaved(minutes: number): string {
  if (minutes === 0) return '—'
  if (minutes < 60) return `${minutes} min`
  const h = Math.floor(minutes / 60)
  const m = minutes % 60
  return m === 0 ? `${h}h` : `${h}h ${m}m`
}

const cardShell = 'bg-white/5 border border-white/10 rounded-2xl px-6 py-5'
const cardLabel = 'text-[11px] uppercase tracking-widest text-gray-500 mb-3'
const baselinePill = 'inline-flex items-center rounded-full bg-white/5 border border-white/10 px-4 py-1.5 text-sm text-gray-500'

export default function RoiCards({ totalPostedReplies }: Props) {
  const timeSaved = formatTimeSaved(totalPostedReplies * 18)

  return (
    <div>
      <div className="mb-5 pl-3 border-l-2 border-[#F5B84B]/40">
        <h2 className="text-white text-sm font-semibold">Your Impact</h2>
        <p className="text-gray-500 text-xs mt-0.5">Activity tracked since you joined Ominvo</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">

        {/* Card 1: Time Saved */}
        <div className={cardShell}>
          <p className={cardLabel}>Time Saved</p>
          <p className={`font-semibold text-[2rem] leading-none ${timeSaved === '—' ? 'text-gray-600' : 'text-white'}`}>
            {timeSaved}
          </p>
          {totalPostedReplies > 0 ? (
            <p className="text-gray-400 text-sm mt-2">
              From {totalPostedReplies} AI {totalPostedReplies === 1 ? 'reply' : 'replies'} posted
            </p>
          ) : (
            <p className="text-gray-400 text-sm mt-2">
              Post your first AI reply to start tracking
            </p>
          )}
          <p className="text-gray-500 text-xs mt-1">vs ~18 min avg manual reply</p>
        </div>

        {/* Card 2: Rating Lift */}
        <div className={cardShell}>
          <p className={cardLabel}>Rating Lift</p>
          <p className="font-semibold text-[2.25rem] leading-none text-gray-400">—</p>
          <span className={`${baselinePill} mt-3`}>Building baseline</span>
          <p className="text-gray-500 text-xs mt-2">1 star = 5–9% more revenue</p>
        </div>

        {/* Card 3: Revenue Impact */}
        <div className={cardShell}>
          <p className={cardLabel}>Revenue Impact</p>
          <p className="font-semibold text-[2.25rem] leading-none text-gray-400">—</p>
          <span className={`${baselinePill} mt-3`}>Building baseline</span>
          <p className="text-gray-500 text-xs mt-2">Estimated · unlocks when baseline is set</p>
        </div>

      </div>
    </div>
  )
}
