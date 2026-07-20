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

const TWEMOJI_BASE = 'https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/svg'

const COUNTRIES = [
  { key: 'us', flagSrc: `${TWEMOJI_BASE}/1f1fa-1f1f8.svg`, label: 'United States' },
  { key: 'ca', flagSrc: `${TWEMOJI_BASE}/1f1e8-1f1e6.svg`, label: 'Canada' },
  { key: 'uk', flagSrc: `${TWEMOJI_BASE}/1f1ec-1f1e7.svg`, label: 'United Kingdom' },
  { key: 'au', flagSrc: `${TWEMOJI_BASE}/1f1e6-1f1fa.svg`, label: 'Australia' },
  { key: 'other', flagSrc: `${TWEMOJI_BASE}/1f30d.svg`, label: 'Other' },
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
            <img
              src={c.flagSrc}
              alt=""
              width={20}
              height={20}
              loading="lazy"
              className="w-5 h-5 flex-shrink-0"
            />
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
