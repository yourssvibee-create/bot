interface Props {
  totalPostedReplies: number
}

export default function RoiCards({ totalPostedReplies }: Props) {
  const TIME_PER_REPLY = 18
  const timeSaved = totalPostedReplies * TIME_PER_REPLY

  return (
    <div className="mb-8">
      <div className="mb-5 pl-3 border-l-2 border-[#F5B84B]/40">
        <h2 className="text-white text-xl font-semibold">Your Impact</h2>
        <p className="text-gray-500 text-xs mt-0.5">Activity tracked since you joined Ominvo</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">

        <div className="bg-white/5 border border-white/10 rounded-2xl p-5">
          <p className="text-[11px] uppercase tracking-widest text-gray-500 mb-3">Time Saved</p>
          <p className="text-white font-semibold text-3xl leading-none mb-1">
            {timeSaved} <span className="text-base font-normal text-gray-400">min</span>
          </p>
          <p className="text-gray-500 text-xs mt-2">
            From {totalPostedReplies} AI {totalPostedReplies === 1 ? 'reply' : 'replies'} posted
          </p>
          <p className="text-gray-600 text-xs mt-0.5">vs ~18 min avg manual reply</p>
        </div>

        <div className="bg-white/5 border border-white/10 rounded-2xl p-5">
          <p className="text-[11px] uppercase tracking-widest text-gray-500 mb-3">Rating Lift</p>
          <p className="text-gray-600 font-semibold text-3xl leading-none mb-1">—</p>
          <span className="inline-flex items-center rounded-full border border-white/10 bg-white/5 px-2.5 py-1 text-[11px] text-gray-500 mt-2">
            Building baseline
          </span>
          <p className="text-gray-600 text-xs mt-2">1 star = 5–9% more revenue</p>
        </div>

        <div className="bg-white/5 border border-white/10 rounded-2xl p-5">
          <p className="text-[11px] uppercase tracking-widest text-gray-500 mb-3">Revenue Impact</p>
          <p className="text-gray-600 font-semibold text-3xl leading-none mb-1">—</p>
          <span className="inline-flex items-center rounded-full border border-white/10 bg-white/5 px-2.5 py-1 text-[11px] text-gray-500 mt-2">
            Building baseline
          </span>
          <p className="text-gray-600 text-xs mt-2">Estimated · unlocks when baseline is set</p>
        </div>

      </div>
    </div>
  )
}
