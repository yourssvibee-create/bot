'use client'

import { useEffect, useState } from 'react'

type Counts = {
  us: number
  ca: number
  uk: number
  au: number
  other: number
  total: number
}

const COUNTRIES = [
  { key: 'us', flag: '🇺🇸', label: 'United States' },
  { key: 'ca', flag: '🇨🇦', label: 'Canada' },
  { key: 'uk', flag: '🇬🇧', label: 'United Kingdom' },
  { key: 'au', flag: '🇦🇺', label: 'Australia' },
  { key: 'other', flag: '🌍', label: 'Other' },
] as const

export default function CountryCounter() {
  const [counts, setCounts] = useState<Counts | null>(null)

  useEffect(() => {
    let cancelled = false
    fetch('/api/waitlist/counts')
      .then((r) => (r.ok ? r.json() : null))
      .then((data) => {
        if (!cancelled && data) setCounts(data)
      })
      .catch(() => {}) // silent — no error UI on landing
    return () => { cancelled = true }
  }, [])

  if (!counts) return null // during load, render nothing (no skeleton — keep page quiet)

  return (
    <section className="w-full max-w-4xl mx-auto px-6 py-16">
      <p className="text-center text-gray-500 text-xs uppercase tracking-widest mb-8">
        Joining from
      </p>
      <div className="flex flex-wrap justify-center gap-3">
        {COUNTRIES.map((c) => (
          <div key={c.key} className="flex items-center gap-2 px-4 py-2 rounded-full bg-white/[0.04] border border-white/10">
            <span className="text-lg leading-none">{c.flag}</span>
            <span className="text-sm text-gray-300">{c.label}</span>
            <span className="text-sm text-[#F5B84B] font-medium tabular-nums">
              {counts[c.key as keyof Counts]}
            </span>
          </div>
        ))}
      </div>
    </section>
  )
}
