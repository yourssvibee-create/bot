'use client'

import { useState, useEffect } from 'react'
import { useSearchParams } from 'next/navigation'
import Link from 'next/link'
import { INDUSTRY_DATA } from '@/components/industries/IndustryData'
import IndustryDataBlock from '@/components/industries/IndustryDataBlock'
import Pricing from '@/components/home/Pricing'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'

const LIFT_BY_INDUSTRY: Record<string, number> = {
  salons: 0.062,
  restaurants: 0.074,
  gyms: 0.048,
  dental: 0.056,
  'med-spas': 0.078,
  'auto-services': 0.054,
  'home-services': 0.060,
}
const CHAD_ANNUAL = 360
const STAR_LIFT_LABEL = '+0.2★'

export default function RoiCalculatorClient() {
  const [revenue, setRevenue] = useState<number>(30000)
  const [industry, setIndustry] = useState<keyof typeof INDUSTRY_DATA>('med-spas')
  const searchParams = useSearchParams()

  useEffect(() => {
    const ind = searchParams.get('industry')
    if (ind !== null && ind in INDUSTRY_DATA) {
      setIndustry(ind)
    }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const lift = LIFT_BY_INDUSTRY[industry] ?? 0.06
  const gross = Math.round(revenue * 12 * lift)
  const net = gross - CHAD_ANNUAL
  const industryName = INDUSTRY_DATA[industry].name

  return (
    <>
      <SiteHeader />

      <main className="bg-[#0A0A0A] min-h-screen text-white">

        {/* [1] HERO */}
        <section className="max-w-4xl mx-auto px-6 pt-20 pb-0">
          <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-6">ROI Calculator</p>
          <h1 className="font-serif text-3xl md:text-5xl leading-tight"
                        style={{ background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent' }}>
                                    See exactly what review management is worth to your {industryName.toLowerCase()}.
                                              </h1>
          <p className="mt-6 text-lg text-gray-400 max-w-2xl leading-relaxed">
            I built this so you can verify the math yourself. No black box. No marketing bullshit. Real lift numbers from real research, your inputs, transparent arithmetic.
          </p>
        </section>

        {/* [2] CALCULATOR CARD */}
        <section className="max-w-4xl mx-auto px-6">
          <div className="mt-12 bg-[#161616] rounded-2xl p-8 border border-white/[0.06]">

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">

              {/* Revenue input */}
              <div>
                <label className="block text-xs text-gray-400 mb-2 uppercase tracking-[0.1em]">
                  Monthly revenue ($USD)
                </label>
                <div className="flex items-center bg-black/40 border border-white/10 rounded-lg overflow-hidden">
                  <span className="pl-4 text-gray-400 text-2xl select-none">$</span>
                  <input
                    type="number"
                    value={revenue}
                    onChange={(e) => setRevenue(Math.max(0, Number(e.target.value)))}
                    min={0}
                    max={10000000}
                    step={1000}
                    className="flex-1 bg-transparent px-2 py-3 text-white text-2xl focus:outline-none"
                  />
                </div>
              </div>

              {/* Industry select */}
              <div>
                <label className="block text-xs text-gray-400 mb-2 uppercase tracking-[0.1em]">
                  Your industry
                </label>
                <select
                  value={industry}
                  onChange={(e) => setIndustry(e.target.value)}
                  className="w-full bg-black/40 border border-white/10 rounded-lg px-4 py-3 text-white text-sm focus:outline-none appearance-none cursor-pointer"
                >
                  {Object.entries(INDUSTRY_DATA).map(([slug, d]) => (
                    <option key={slug} value={slug} className="bg-[#161616]">
                      {d.name}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            {/* MATH DISPLAY */}
            <div className="mt-8 border-t border-white/[0.06] pt-6">
              <div className="space-y-3 font-mono text-sm">

                {/* Line 1: revenue × months × lift% */}
                <div className="flex flex-wrap items-baseline gap-x-2 gap-y-1 text-gray-400">
                  <span className="text-white">${revenue.toLocaleString()}</span>
                  <span style={{ color: '#F5B84B' }}>×</span>
                  <span>12 months</span>
                  <span style={{ color: '#F5B84B' }}>×</span>
                  <span>{(lift * 100).toFixed(1)}% (typical lift for {industryName} from {STAR_LIFT_LABEL})</span>
                </div>

                {/* Line 2: = gross */}
                <div className="flex flex-wrap items-baseline gap-x-2 gap-y-1 text-gray-400">
                  <span style={{ color: '#F5B84B' }}>=</span>
                  <span className="text-white font-semibold">${gross.toLocaleString()}</span>
                  <span>gross annual impact</span>
                </div>

                {/* Line 3: − Chad cost */}
                <div className="flex flex-wrap items-baseline gap-x-2 gap-y-1 text-gray-400">
                  <span style={{ color: '#F5B84B' }}>−</span>
                  <span className="text-white">${CHAD_ANNUAL}</span>
                  <span>Ominvo cost (Chad plan)</span>
                </div>

                {/* Line 4: = net (big) */}
                <div className="flex flex-wrap items-baseline gap-x-2 gap-y-1 pt-3 border-t border-white/[0.06]">
                  <span style={{ color: '#F5B84B' }}>=</span>
                  <span className="font-serif text-4xl font-bold" style={{ color: '#F5B84B' }}>
                    ${net.toLocaleString()}
                  </span>
                  <span className="text-gray-400 text-sm self-end pb-1">net annual impact</span>
                </div>
              </div>

              <p className="mt-4 text-xs text-gray-600">
                If you switch to Ominvo and your average rating improves by 0.2 stars, this is the revenue impact.
              </p>
            </div>
          </div>
        </section>

        {/* [3] INDUSTRY DATA BLOCK */}
        <div className="mt-16" key={industry}>
          <IndustryDataBlock data={INDUSTRY_DATA[industry]} />
        </div>

        {/* [4] WAITLIST CTA */}
        <section className="mt-20 py-16 text-center border-y border-white/[0.06] px-4">
          <h2 className="font-serif text-3xl" style={{ background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent' }}>Be among the first to make this real.</h2>
          <p className="mt-3 text-base text-gray-400 max-w-md mx-auto">
            We&apos;re inviting the first 20 owners into private beta in July. Founding pricing locked for life.
          </p>
          <Link
            href="/signup"
            className="mt-8 inline-flex items-center gap-2 px-8 py-3 bg-[#F5B84B] text-black font-semibold rounded-full hover:bg-[#e5a93b] transition-colors"
          >
            Join the waitlist →
          </Link>
          <p className="mt-4 text-sm text-gray-500">Currently 16 / 20 spots remaining</p>
        </section>

        {/* [5] PRICING */}
        <Pricing />

      </main>

      <SiteFooter />
    </>
  )
}
