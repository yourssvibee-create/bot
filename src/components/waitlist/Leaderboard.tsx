'use client'

import { useEffect, useState } from 'react'

type LeaderboardEntry = {
  display_name: string
  count: number
}

export default function Leaderboard() {
  const [entries, setEntries] = useState<LeaderboardEntry[] | null>(null)
  const [errored, setErrored] = useState(false)

  useEffect(() => {
    let cancelled = false
    fetch('/api/waitlist/leaderboard')
      .then((r) => (r.ok ? r.json() : null))
      .then((data) => {
        if (!cancelled && data) setEntries(data.leaderboard)
      })
      .catch(() => {
        if (!cancelled) setErrored(true)
      })
    return () => { cancelled = true }
  }, [])

  if (errored) return <p className="text-gray-600 text-xs text-center">Couldn&apos;t load leaderboard.</p>

  if (!entries) return null // during load, render nothing (no skeleton — keep page quiet)

  const isEmpty = entries.length < 3 || entries.every((e) => e.count === 0)

  return (
    <div className="rounded-2xl bg-white/[0.06] border border-white/10 backdrop-blur-sm p-5">
      <p className="text-xs uppercase tracking-widest text-gray-500 mb-4">Top referrers</p>
      {isEmpty ? (
        <p className="text-gray-400 text-sm leading-relaxed">
          Be the first to refer — earn a free month per signup
        </p>
      ) : (
        <div className="space-y-2">
          {entries.map((entry, i) => (
            <div key={`${entry.display_name}-${i}`} className="flex items-center gap-2 text-sm">
              <span className="text-[#F5B84B] font-semibold tabular-nums w-4">{i + 1}</span>
              <span className="text-gray-200">{entry.display_name}</span>
              <span className="text-gray-600">·</span>
              <span className="text-gray-400">{entry.count} referral{entry.count === 1 ? '' : 's'}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
