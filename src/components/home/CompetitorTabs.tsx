'use client'

import { useState } from 'react'
import Link from 'next/link'

interface Tab {
  id: string
  label: string
  href: string
  built: boolean
  startingPrice: string
  setupFee: string
  contract: string
  yearOneCost: string
  builtFor: string
  verdict: string
}

const TABS: Tab[] = [
  {
    id: 'birdeye',
    label: 'Birdeye',
    href: '/vs/birdeye',
    built: true,
    startingPrice: '$299/mo',
    setupFee: '$500–$1,500',
    contract: 'Annual required',
    yearOneCost: '$4,088–$5,088',
    builtFor: 'Multi-location enterprise',
    verdict: "Great product. Wrong customer. You'll pay for 47 features built for chains with 50 locations.",
  },
  {
    id: 'podium',
    label: 'Podium',
    href: '/vs/podium',
    built: false,
    startingPrice: '$399/mo',
    setupFee: '$200–$500',
    contract: 'Annual required',
    yearOneCost: '$5,000–$5,300',
    builtFor: 'Multi-location + SMS heavy',
    verdict: 'SMS-first platform. AI replies are a $99/mo add-on. Built for businesses with dedicated marketing staff.',
  },
  {
    id: 'gradeus',
    label: 'Grade.us',
    href: '/vs/grade.us',
    built: false,
    startingPrice: '$110/mo',
    setupFee: 'None',
    contract: 'Monthly available',
    yearOneCost: '$1,320',
    builtFor: 'Agencies managing multiple clients',
    verdict: "Agency tool resold to businesses. No AI replies, no auto-monitoring. You'd still be doing the work manually.",
  },
  {
    id: 'reviewtrackers',
    label: 'ReviewTrackers',
    href: '/vs/reviewtrackers',
    built: false,
    startingPrice: '$119/mo',
    setupFee: 'None',
    contract: 'Annual required',
    yearOneCost: '$1,428',
    builtFor: 'Enterprise reporting + analytics',
    verdict: 'Built for enterprise reporting teams. Powerful dashboards, no AI replies, no single-location pricing.',
  },
]

function StatRow({ label, value, muted }: { label: string; value: string; muted?: boolean }) {
  return (
    <div className="flex items-center justify-between py-2 border-b border-white/[0.06] last:border-b-0">
      <span className="font-sans text-xs text-gray-500">{label}</span>
      <span className={`font-sans text-xs font-medium ${muted ? 'text-gray-400' : 'text-white'}`}>{value}</span>
    </div>
  )
}

function CheckRow({ label }: { label: string }) {
  return (
    <div className="flex items-center gap-2 py-1.5">
      <span className="text-[#F5B84B] font-bold text-sm leading-none">✓</span>
      <span className="font-sans text-xs text-gray-300">{label}</span>
    </div>
  )
}

export default function CompetitorTabs() {
  const [activeId, setActiveId] = useState('birdeye')
  const activeTab = TABS.find(t => t.id === activeId) ?? TABS[0]

  return (
    <section className="bg-[#0A0A0A] py-20 px-4 sm:px-6 md:px-12">
      <div className="max-w-5xl mx-auto">

        {/* Eyebrow */}
        <p className="font-sans text-xs tracking-[0.2em] uppercase text-[#F5B84B] font-medium mb-4 text-center">
          WHY OMINVO
        </p>

        {/* Heading */}
        <h2 className="font-serif text-4xl md:text-5xl text-white font-bold text-center leading-tight mb-4">
          We built this for you,<br />not enterprise.
        </h2>

        {/* Subtext */}
        <p className="font-sans text-gray-400 text-lg text-center max-w-2xl mx-auto mb-12">
          The tools small businesses are stuck using were built for 50-location chains.
          Here&apos;s what you&apos;re actually paying for.
        </p>

        {/* Tab bar */}
        <div className="flex gap-8 border-b border-white/10 mb-10 overflow-x-auto">
          {TABS.map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveId(tab.id)}
              className={`font-sans text-sm whitespace-nowrap pb-2 transition-colors ${
                activeId === tab.id
                  ? 'text-white border-b-2 border-[#F5B84B] font-medium'
                  : 'text-gray-500 hover:text-gray-300 cursor-pointer'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* Tab content */}
        {activeTab.built ? (
          /* Full comparison card */
          <div className="bg-white/5 border border-white/10 rounded-xl p-6 sm:p-8">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-6 sm:gap-10">

              {/* Competitor side */}
              <div>
                <p className="font-sans text-xs uppercase tracking-wider text-gray-500 mb-3">
                  {activeTab.label}
                </p>
                <p className="font-serif text-4xl text-red-400 font-bold mb-1">
                  {activeTab.startingPrice}
                </p>
                <p className="font-sans text-gray-600 text-xs mb-5">starting price</p>
                <div>
                  <StatRow label="Setup fee" value={activeTab.setupFee} muted />
                  <StatRow label="Contract" value={activeTab.contract} muted />
                  <StatRow label="Year-one cost" value={activeTab.yearOneCost} muted />
                  <StatRow label="Built for" value={activeTab.builtFor} muted />
                </div>
              </div>

              {/* Ominvo side */}
              <div>
                <p className="font-sans text-xs uppercase tracking-wider text-[#F5B84B] mb-3">
                  Ominvo
                </p>
                <p className="font-serif text-4xl text-[#F5B84B] font-bold mb-1">
                  Free
                </p>
                <p className="font-sans text-gray-600 text-xs mb-5">to start</p>
                <div className="mb-4">
                  <StatRow label="Setup fee" value="None" />
                  <StatRow label="Contract" value="Month-to-month" />
                  <StatRow label="Year-one cost" value="$0–$288" />
                  <StatRow label="Built for" value="Single-location small business" />
                </div>
                <div className="pt-2">
                  <CheckRow label="Free tier" />
                  <CheckRow label="AI replies included" />
                  <CheckRow label="No onboarding call required" />
                </div>
              </div>
            </div>

            {/* Verdict */}
            <p className="font-sans text-gray-400 text-sm italic mt-8 pt-6 border-t border-white/[0.06]">
              {activeTab.verdict}
            </p>

            {/* CTA */}
            <div className="mt-6">
              <Link
                href={activeTab.href}
                className="inline-block border border-[#F5B84B]/40 text-[#F5B84B] px-6 py-2 rounded-full text-sm hover:bg-[#F5B84B]/10 transition-colors font-sans"
              >
                See full comparison →
              </Link>
            </div>
          </div>
        ) : (
          /* Coming soon state */
          <div className="bg-white/5 border border-white/10 rounded-xl p-6 sm:p-8 relative overflow-hidden">
            {/* Blurred content underneath */}
            <div className="opacity-40 select-none pointer-events-none">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-6 sm:gap-10">
                <div>
                  <p className="font-sans text-xs uppercase tracking-wider text-gray-500 mb-3">
                    {activeTab.label}
                  </p>
                  <p className="font-serif text-4xl text-red-400 font-bold mb-1">
                    {activeTab.startingPrice}
                  </p>
                  <p className="font-sans text-gray-600 text-xs mb-5">starting price</p>
                  <div>
                    <StatRow label="Setup fee" value={activeTab.setupFee} muted />
                    <StatRow label="Contract" value={activeTab.contract} muted />
                    <StatRow label="Year-one cost" value={activeTab.yearOneCost} muted />
                    <StatRow label="Built for" value={activeTab.builtFor} muted />
                  </div>
                </div>
                <div>
                  <p className="font-sans text-xs uppercase tracking-wider text-[#F5B84B] mb-3">
                    Ominvo
                  </p>
                  <p className="font-serif text-4xl text-[#F5B84B] font-bold mb-1">Free</p>
                  <p className="font-sans text-gray-600 text-xs mb-5">to start</p>
                  <div>
                    <StatRow label="Setup fee" value="None" />
                    <StatRow label="Contract" value="Month-to-month" />
                    <StatRow label="Year-one cost" value="$0–$288" />
                    <StatRow label="Built for" value="Single-location small business" />
                  </div>
                </div>
              </div>
              <p className="font-sans text-gray-400 text-sm italic mt-8 pt-6 border-t border-white/[0.06]">
                {activeTab.verdict}
              </p>
            </div>

            {/* Coming soon overlay */}
            <div className="absolute inset-0 flex flex-col items-center justify-center gap-3">
              <span className="inline-flex items-center bg-white/5 border border-white/10 text-gray-400 text-xs font-medium px-4 py-2 rounded-full">
                Full comparison coming soon
              </span>
              <span className="font-sans text-gray-600 text-xs">Building Day 46+</span>
            </div>
          </div>
        )}
      </div>
    </section>
  )
}
