import type { Metadata } from 'next'
import Link from 'next/link'
import { DollarSign, Target, Zap } from 'lucide-react'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import SunEffect from '@/components/home/SunEffect'

export const metadata: Metadata = {
  title: 'Why Ominvo — Built for Single-Location Small Business',
  description:
    'Birdeye starts at $299/month. Podium starts at $399/month. Ominvo starts free. Here is why single-location small businesses are overpaying for tools built for enterprise.',
}

const GRADIENT_HEADING = {
  background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)',
  WebkitBackgroundClip: 'text' as const,
  backgroundClip: 'text' as const,
  color: 'transparent' as const,
}

const GOLD_DIVIDER = (
  <div className="max-w-5xl mx-auto px-4 sm:px-6 md:px-12">
    <div className="w-full h-px bg-gradient-to-r from-transparent via-[#F5B84B]/40 to-transparent" />
  </div>
)

type CellVal = boolean | string

interface TableRow {
  feature: string
  birdeye: CellVal
  podium: CellVal
  ominvo: CellVal
}

const TABLE_ROWS: TableRow[] = [
  { feature: 'Google review monitoring',   birdeye: true,               podium: true,                ominvo: true },
  { feature: 'Instant review alerts',      birdeye: true,               podium: true,                ominvo: true },
  { feature: 'AI reply drafting',          birdeye: true,               podium: '— (add-on $99/mo)', ominvo: true },
  { feature: 'AI replies in base price',   birdeye: true,               podium: false,               ominvo: true },
  { feature: 'Response rate tracking',     birdeye: true,               podium: 'Limited',           ominvo: true },
  { feature: 'Rating trend chart',         birdeye: true,               podium: false,               ominvo: true },
  { feature: 'Star distribution',          birdeye: true,               podium: false,               ominvo: true },
  { feature: 'Review velocity',            birdeye: true,               podium: false,               ominvo: true },
  { feature: 'Competitor tracking',        birdeye: 'Growth ($349/mo)', podium: false,               ominvo: 'GigaChad ($79/mo)' },
  { feature: 'Free tier',                  birdeye: false,              podium: false,               ominvo: true },
  { feature: 'No annual contract',         birdeye: false,              podium: false,               ominvo: true },
  { feature: 'Setup fee',                  birdeye: '$500–$1,500',      podium: '$200–$500',         ominvo: 'None' },
  { feature: 'Year-one cost (1 location)', birdeye: '$4,500–$5,100',    podium: '$5,200–$6,500',     ominvo: '$288' },
]

function TableCell({ val, isOminvo }: { val: CellVal; isOminvo?: boolean }) {
  if (val === true) {
    return <span className="text-[#F5B84B] font-bold text-base">✓</span>
  }
  if (val === false) {
    return <span className="text-gray-600">—</span>
  }
  return (
    <span className={isOminvo ? 'text-white text-sm' : 'text-gray-400 text-sm'}>{val}</span>
  )
}

export default function WhyUsPage() {
  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      {/* SECTION 1 — HERO */}
      <section className="relative px-4 sm:px-6 md:px-12 pt-20 sm:pt-28 pb-16 sm:pb-20 overflow-hidden">
        <SunEffect />
        <div className="relative z-10 max-w-4xl mx-auto text-center">
          <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] font-medium mb-4">
            Why Ominvo
          </p>
          <h1
            className="font-serif text-4xl sm:text-5xl md:text-6xl leading-tight mb-6"
            style={GRADIENT_HEADING}
          >
            Built for your business. Not for a franchise.
          </h1>
          <p className="text-gray-400 text-base sm:text-lg max-w-2xl mx-auto mb-8 leading-relaxed">
            Birdeye and Podium are built for franchises and regional chains managing 10+ locations with dedicated marketing teams. Their pricing assumes a Director of Marketing approving the invoice. If you run one location — salon, restaurant, gym, dental, med spa, auto, home services — you are paying enterprise prices for features you will never open. Ominvo GigaChad at $79/month gives you everything Birdeye&apos;s Growth plan does at $349/month per location. Same competitor tracking. Same analytics. One location. One price.
          </p>
          <div className="flex flex-col sm:flex-row gap-3 justify-center mb-6">
            <Link
              href="/waitlist"
              className="inline-block bg-[#F5B84B] text-black rounded-full px-7 py-3.5 text-sm font-bold hover:bg-[#e5a93b] transition-colors"
            >
              Join the waitlist
            </Link>
            <Link
              href="/pricing"
              className="inline-block border border-white/20 text-white rounded-full px-7 py-3.5 text-sm font-medium hover:bg-white/5 transition-colors"
            >
              See pricing
            </Link>
          </div>
          <div className="inline-flex items-center bg-white/[0.04] border border-white/[0.08] rounded-full px-4 py-1.5">
            <span className="text-xs text-gray-400">
              GigaChad: $79/mo annual · Birdeye Growth equivalent at $349/mo per location
            </span>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 2 — PRICE REALITY */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="font-serif text-3xl sm:text-4xl mb-4" style={GRADIENT_HEADING}>
              What you actually pay in year one.
            </h2>
            <p className="text-gray-400 text-base max-w-2xl mx-auto">
              Not the monthly headline. The real first-year cost for a single location.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            {/* Birdeye card */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-8 flex flex-col">
              <p className="text-white font-semibold text-lg mb-3">Birdeye</p>
              <p className="font-serif text-4xl text-white mb-1">$4,500–$5,100</p>
              <p className="text-gray-500 text-sm mb-6">per location, year one</p>
              <ul className="space-y-1.5 flex-1">
                {[
                  '$299/mo base (annual contract)',
                  '$500–$1,500 setup fee',
                  '8% Innovation Fee at renewal',
                  'Requires Growth plan ($349) for competitor tracking',
                ].map(item => (
                  <li key={item} className="text-xs text-gray-500 flex gap-2">
                    <span className="text-gray-600 flex-shrink-0">·</span>
                    {item}
                  </li>
                ))}
              </ul>
              <div className="mt-6">
                <span className="inline-flex items-center bg-amber-500/10 border border-amber-500/20 text-amber-400 text-xs font-semibold px-3 py-1 rounded-full">
                  Annual contract required
                </span>
              </div>
            </div>

            {/* Podium card */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-8 flex flex-col">
              <p className="text-white font-semibold text-lg mb-3">Podium</p>
              <p className="font-serif text-4xl text-white mb-1">$5,200–$6,500</p>
              <p className="text-gray-500 text-sm mb-6">per location, year one</p>
              <ul className="space-y-1.5 flex-1">
                {[
                  '$399/mo base (annual contract)',
                  '$99/mo extra for AI replies',
                  '$200–$500 setup fee',
                  '10DLC carrier registration fees',
                  'D- BBB rating (contract disputes)',
                ].map(item => (
                  <li key={item} className="text-xs text-gray-500 flex gap-2">
                    <span className="text-gray-600 flex-shrink-0">·</span>
                    {item}
                  </li>
                ))}
              </ul>
              <div className="mt-6">
                <span className="inline-flex items-center bg-amber-500/10 border border-amber-500/20 text-amber-400 text-xs font-semibold px-3 py-1 rounded-full">
                  Annual contract required
                </span>
              </div>
            </div>

            {/* Ominvo card */}
            <div className="bg-[#161616] border border-[#F5B84B]/30 rounded-2xl p-8 flex flex-col">
              <p className="text-[#F5B84B] font-semibold text-lg mb-3">Ominvo</p>
              <p className="font-serif text-4xl text-[#F5B84B] mb-1">$948</p>
              <p className="text-gray-500 text-sm mb-6">per year on GigaChad annual</p>
              <ul className="space-y-1.5 flex-1">
                {[
                  '$79/mo on annual billing',
                  'Competitor tracking included',
                  'No setup fee',
                  'No annual contract — cancel anytime',
                  'AI replies + analytics + competitor tracking',
                ].map(item => (
                  <li key={item} className="text-xs text-gray-500 flex gap-2">
                    <span className="text-gray-600 flex-shrink-0">·</span>
                    {item}
                  </li>
                ))}
              </ul>
              <div className="mt-6">
                <span className="inline-flex items-center bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs font-semibold px-3 py-1 rounded-full">
                  1/4 the cost of Birdeye Growth ($349/mo per location)
                </span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 2B — DASHBOARD MOCK */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="font-serif text-3xl sm:text-4xl mb-4" style={GRADIENT_HEADING}>
              This is the dashboard you actually get.
            </h2>
            <p className="text-gray-400 text-base max-w-2xl mx-auto">
              Built for one location. Not buried inside a multi-tenant enterprise interface.
            </p>
          </div>

          {/* Dashboard mock */}
          <div className="rounded-2xl border border-white/[0.08] overflow-hidden bg-[#0A0A0A]">
            {/* Top nav */}
            <div className="flex items-center justify-between px-6 py-4 border-b border-white/[0.08]">
              <div className="flex items-center gap-6">
                <span className="font-serif text-white text-lg">Ominvo</span>
                <div className="flex items-center gap-4 text-xs">
                  <span className="text-[#F5B84B] border-b-2 border-[#F5B84B] pb-1">Dashboard</span>
                  <span className="text-gray-500">Reviews</span>
                  <span className="text-gray-500">Settings</span>
                </div>
              </div>
              <div className="flex items-center gap-3 text-xs">
                <span className="text-gray-500">owner@business.com</span>
                <span className="border border-white/20 rounded-md px-3 py-1 text-gray-300">Logout</span>
              </div>
            </div>

            {/* Stats bar */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3 p-6">
              {[
                { num: '4.7', label: 'Average Rating', sub: '↑ 0.2 this month', subClass: 'text-emerald-400' },
                { num: '8', label: 'Reviews This Month', sub: '↑ 3 vs last month', subClass: 'text-emerald-400' },
                { num: '62%', label: 'Response Rate', sub: '5 of 8 replied', subClass: 'text-gray-500' },
                { num: '3', label: 'Needs Reply', sub: 'oldest is 3 days ago', subClass: 'text-amber-400' },
              ].map(stat => (
                <div key={stat.label} className="bg-[#161616] border border-white/[0.12] rounded-2xl p-5">
                  <p className="font-serif text-3xl text-white mb-1">{stat.num}</p>
                  <p className="text-sm text-gray-400">{stat.label}</p>
                  <p className={`text-xs mt-1 ${stat.subClass}`}>{stat.sub}</p>
                </div>
              ))}
            </div>

            {/* Platform tabs */}
            <div className="px-6 pb-3 flex flex-wrap items-center gap-2">
              <span className="bg-white text-black text-xs font-medium rounded-full px-3 py-1">Google (8)</span>
              <span className="border border-white/10 text-gray-600 text-xs rounded-full px-3 py-1">Facebook · Soon</span>
              <span className="border border-white/10 text-gray-600 text-xs rounded-full px-3 py-1">Trustpilot · Soon</span>
              <span className="bg-white/5 border border-white/10 text-gray-400 text-xs rounded-full px-3 py-1 flex items-center gap-1">🔒 Approval Queue</span>
            </div>

            {/* Review cards */}
            <div className="px-6 pb-6 space-y-3">
              {/* Card 1 — replied */}
              <div className="bg-white/5 border border-white/10 rounded-2xl p-4 flex items-start gap-3">
                <div className="w-9 h-9 rounded-full bg-violet-500/20 border border-violet-500/20 flex items-center justify-center text-violet-300 text-xs font-semibold">SM</div>
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1 flex-wrap">
                    <span className="text-white text-sm font-medium">Sarah Mitchell</span>
                    <span className="bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-[10px] px-2 py-0.5 rounded-full">Replied</span>
                    <span className="text-xs text-gray-500 ml-auto">2 days ago</span>
                  </div>
                  <div className="flex gap-0.5 mb-1">
                    {[1,2,3,4,5].map(s => <span key={s} className="text-[#EF9F27] text-xs">★</span>)}
                  </div>
                  <p className="text-gray-300 text-xs leading-relaxed line-clamp-2">Absolutely love this place. The staff is incredibly warm and the results were amazing.</p>
                </div>
              </div>

              {/* Card 2 — needs reply, urgent */}
              <div className="bg-white/5 border border-[#F5B84B]/60 border-l-[3px] rounded-2xl p-4 flex items-start gap-3">
                <div className="w-9 h-9 rounded-full bg-sky-500/20 border border-sky-500/20 flex items-center justify-center text-sky-300 text-xs font-semibold">JK</div>
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1 flex-wrap">
                    <span className="text-white text-sm font-medium">James Kowalski</span>
                    <span className="bg-amber-500/10 border border-amber-500/20 text-amber-400 text-[10px] px-2 py-0.5 rounded-full">Needs Reply</span>
                    <span className="bg-[#F5B84B]/10 border border-[#F5B84B]/30 text-[#F5B84B] text-[10px] px-2 py-0.5 rounded-full ml-auto">⏱ Respond now</span>
                  </div>
                  <div className="flex gap-0.5 mb-1">
                    {[1,2].map(s => <span key={s} className="text-[#EF9F27] text-xs">★</span>)}
                    {[3,4,5].map(s => <span key={s} className="text-gray-700 text-xs">★</span>)}
                  </div>
                  <p className="text-gray-300 text-xs leading-relaxed line-clamp-2 mb-2">Waited 45 minutes past my appointment. Service was okay but time management needs serious work.</p>
                  <span className="inline-flex items-center gap-1 bg-white text-black text-[10px] font-semibold rounded-full px-3 py-1">Draft AI Reply</span>
                </div>
              </div>

              {/* Card 3 — overdue */}
              <div className="bg-white/5 border border-red-500/40 border-l-[3px] rounded-2xl p-4 flex items-start gap-3">
                <div className="w-9 h-9 rounded-full bg-rose-500/20 border border-rose-500/20 flex items-center justify-center text-rose-300 text-xs font-semibold">RB</div>
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1 flex-wrap">
                    <span className="text-white text-sm font-medium">Rachel Burns</span>
                    <span className="bg-amber-500/10 border border-amber-500/20 text-amber-400 text-[10px] px-2 py-0.5 rounded-full">Needs Reply</span>
                    <span className="bg-red-500/10 border border-red-500/20 text-red-400 text-[10px] px-2 py-0.5 rounded-full ml-auto">Overdue</span>
                  </div>
                  <div className="flex gap-0.5 mb-1">
                    <span className="text-[#EF9F27] text-xs">★</span>
                    {[2,3,4,5].map(s => <span key={s} className="text-gray-700 text-xs">★</span>)}
                  </div>
                  <p className="text-gray-300 text-xs leading-relaxed line-clamp-2 mb-2">Very disappointed. My appointment was cancelled last minute with no explanation. Won&apos;t be returning.</p>
                  <span className="inline-flex items-center gap-1 bg-white text-black text-[10px] font-semibold rounded-full px-3 py-1">Draft AI Reply</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 2C — HOW THE DASHBOARD WORKS */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="font-serif text-3xl sm:text-4xl mb-4" style={GRADIENT_HEADING}>
              How the dashboard works.
            </h2>
            <p className="text-gray-400 text-base max-w-2xl mx-auto">
              Four steps. No setup call. No 5-day onboarding.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
            {[
              { num: '1', title: 'Connect Google', body: 'One-click OAuth with your Google Business Profile. Takes 30 seconds. No verification call.' },
              { num: '2', title: 'Reviews flow in', body: 'Every existing review imports automatically. New ones trigger instant alerts to your inbox.' },
              { num: '3', title: 'AI drafts a reply', body: 'Click Draft AI Reply on any review. Get a tailored response in your tone. Edit before posting.' },
              { num: '4', title: 'Track and improve', body: 'Watch your rating trend, response rate, and review velocity climb week by week.' },
            ].map(step => (
              <div key={step.num} className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
                <div className="w-10 h-10 rounded-full bg-[#F5B84B]/15 border border-[#F5B84B]/30 flex items-center justify-center mb-4">
                  <span className="text-[#F5B84B] font-serif text-lg">{step.num}</span>
                </div>
                <p className="text-white font-semibold text-base mb-2">{step.title}</p>
                <p className="text-gray-500 text-sm leading-relaxed">{step.body}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 2D — RATING TREND LINE CHART */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="font-serif text-3xl sm:text-4xl mb-4" style={GRADIENT_HEADING}>
              Watch your rating climb.
            </h2>
            <p className="text-gray-400 text-base max-w-2xl mx-auto">
              The chart Birdeye buries inside multi-location dashboards. We put it front and center.
            </p>
          </div>

          <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-8 max-w-3xl mx-auto">
            <div className="flex items-center justify-between mb-6">
              <p className="text-xs uppercase tracking-[0.16em] text-gray-500">Rating Trend — Last 6 Months</p>
              <span className="bg-[#F5B84B]/10 border border-[#F5B84B]/30 text-[#F5B84B] text-xs font-semibold px-3 py-1 rounded-full">4.7 ★</span>
            </div>

            <svg viewBox="0 0 600 240" className="w-full">
              {/* Grid lines */}
              {[40, 80, 120, 160, 200].map(y => (
                <line key={y} x1={50} y1={y} x2={580} y2={y} stroke="rgba(255,255,255,0.06)" strokeWidth={1} />
              ))}
              {/* Y axis labels */}
              <text x={40} y={45} fill="#6b7280" fontSize={11} textAnchor="end">5.0</text>
              <text x={40} y={85} fill="#6b7280" fontSize={11} textAnchor="end">4.8</text>
              <text x={40} y={125} fill="#6b7280" fontSize={11} textAnchor="end">4.6</text>
              <text x={40} y={165} fill="#6b7280" fontSize={11} textAnchor="end">4.4</text>
              <text x={40} y={205} fill="#6b7280" fontSize={11} textAnchor="end">4.2</text>
              {/* Line — Jan 4.3, Feb 4.4, Mar 4.3, Apr 4.5, May 4.6, Jun 4.7 */}
              <polyline
                points="80,180 180,160 280,180 380,140 480,120 580,80"
                fill="none"
                stroke="#F5B84B"
                strokeWidth={2.5}
                strokeLinecap="round"
                strokeLinejoin="round"
              />
              {/* Data points */}
              <circle cx={80} cy={180} r={4} fill="#F5B84B" />
              <circle cx={180} cy={160} r={4} fill="#F5B84B" />
              <circle cx={280} cy={180} r={4} fill="#F5B84B" />
              <circle cx={380} cy={140} r={4} fill="#F5B84B" />
              <circle cx={480} cy={120} r={4} fill="#F5B84B" />
              <circle cx={580} cy={80} r={5} fill="#F5B84B" />
              {/* X axis labels */}
              {['Jan','Feb','Mar','Apr','May','Jun'].map((m, i) => (
                <text key={m} x={80 + i * 100} y={225} fill="#6b7280" fontSize={11} textAnchor="middle">{m}</text>
              ))}
            </svg>

            <p className="text-xs text-gray-500 italic mt-4 text-center">
              Real example: rating climbed from 4.3 to 4.7 in 6 months by responding to every review.
            </p>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 2E — PIE CHART (review distribution) */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="font-serif text-3xl sm:text-4xl mb-4" style={GRADIENT_HEADING}>
              Where your reviews actually fall.
            </h2>
            <p className="text-gray-400 text-base max-w-2xl mx-auto">
              A 4.7 average can hide a long tail of 1-star reviews. See the full breakdown.
            </p>
          </div>

          <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-8 max-w-md mx-auto text-center">
            <p className="text-xs uppercase tracking-[0.16em] text-gray-500 mb-6">Star Distribution · 60 reviews</p>

            <svg viewBox="0 0 200 200" className="w-56 h-56 mx-auto">
              {/* Donut chart — 5★ 78% / 4★ 12% / 3★ 5% / 2★ 3% / 1★ 2% */}
              {/* Using stroke-dasharray on circles centered on (100,100) radius 70 → circumference = 439.8 */}
              <circle cx={100} cy={100} r={70} fill="none" stroke="#F5B84B" strokeWidth={30} strokeDasharray="343 440" transform="rotate(-90 100 100)" />
              <circle cx={100} cy={100} r={70} fill="none" stroke="#d4a44a" strokeWidth={30} strokeDasharray="53 440" strokeDashoffset="-343" transform="rotate(-90 100 100)" />
              <circle cx={100} cy={100} r={70} fill="none" stroke="#6b7280" strokeWidth={30} strokeDasharray="22 440" strokeDashoffset="-396" transform="rotate(-90 100 100)" />
              <circle cx={100} cy={100} r={70} fill="none" stroke="#4b5563" strokeWidth={30} strokeDasharray="13 440" strokeDashoffset="-418" transform="rotate(-90 100 100)" />
              <circle cx={100} cy={100} r={70} fill="none" stroke="#f43f5e" strokeWidth={30} strokeDasharray="9 440" strokeDashoffset="-431" transform="rotate(-90 100 100)" />
              <text x={100} y={96} textAnchor="middle" fill="white" fontSize={22} fontFamily="serif">4.7</text>
              <text x={100} y={114} textAnchor="middle" fill="#9ca3af" fontSize={10}>avg rating</text>
            </svg>

            <div className="grid grid-cols-1 gap-2 mt-6 text-left max-w-xs mx-auto">
              {[
                { color: '#F5B84B', label: '5 stars', count: '47 · 78%' },
                { color: '#d4a44a', label: '4 stars', count: '7 · 12%' },
                { color: '#6b7280', label: '3 stars', count: '3 · 5%' },
                { color: '#4b5563', label: '2 stars', count: '2 · 3%' },
                { color: '#f43f5e', label: '1 star',  count: '1 · 2%' },
              ].map(row => (
                <div key={row.label} className="flex items-center gap-3 text-xs">
                  <span className="w-2.5 h-2.5 rounded-full flex-shrink-0" style={{ backgroundColor: row.color }} />
                  <span className="text-gray-400 flex-1">{row.label}</span>
                  <span className="text-gray-500">{row.count}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 3 — COMPARISON TABLE */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="font-serif text-3xl sm:text-4xl mb-4" style={GRADIENT_HEADING}>
              Feature for feature.
            </h2>
            <p className="text-gray-400 text-base max-w-2xl mx-auto">
              Every feature that matters for Google review management.
            </p>
          </div>

          <div className="bg-[#111111] border border-white/[0.08] rounded-2xl overflow-hidden max-w-4xl mx-auto">
            {/* Header row */}
            <div className="bg-[#1a1a1a] px-6 py-4 grid grid-cols-4 gap-4">
              <div className="text-sm text-gray-400 font-semibold">Feature</div>
              <div className="text-sm text-gray-400 font-semibold text-center">Birdeye Starter</div>
              <div className="text-sm text-gray-400 font-semibold text-center">Podium Core</div>
              <div className="text-sm text-[#F5B84B] font-semibold text-center">Ominvo Chad</div>
            </div>

            {/* Data rows */}
            {TABLE_ROWS.map((row, i) => (
              <div
                key={row.feature}
                className={`grid grid-cols-4 gap-4 px-6 py-3.5 border-b border-white/[0.06] last:border-b-0 ${
                  i % 2 === 0 ? 'bg-[#111111]' : 'bg-[#131313]'
                }`}
              >
                <div className="text-sm text-gray-300">{row.feature}</div>
                <div className="text-center">
                  <TableCell val={row.birdeye} />
                </div>
                <div className="text-center">
                  <TableCell val={row.podium} />
                </div>
                <div className="text-center">
                  <TableCell val={row.ominvo} isOminvo />
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 4 — BAR CHART */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              Year-one cost. One location.
            </h2>
          </div>

          <div className="max-w-2xl mx-auto bg-[#161616] border border-white/[0.12] rounded-2xl p-8 space-y-6">
            <div className="flex items-center gap-4">
              <span className="w-40 text-sm text-gray-400 flex-shrink-0">Birdeye yr 1</span>
              <div className="flex-1 h-4 bg-white/10 rounded-full overflow-hidden">
                <div className="h-full rounded-full bg-[#6366f1]" style={{ width: '74%' }} />
              </div>
              <span className="text-sm font-semibold text-white w-16 text-right">$4,800</span>
            </div>

            <div className="flex items-center gap-4">
              <span className="w-40 text-sm text-gray-400 flex-shrink-0">Podium yr 1</span>
              <div className="flex-1 h-4 bg-white/10 rounded-full overflow-hidden">
                <div className="h-full rounded-full bg-[#8b5cf6]" style={{ width: '92%' }} />
              </div>
              <span className="text-sm font-semibold text-white w-16 text-right">$5,976</span>
            </div>

            <div className="flex items-center gap-4">
              <span className="w-40 text-sm text-gray-400 flex-shrink-0">Ominvo Chad yr 1</span>
              <div className="flex-1 h-4 bg-white/10 rounded-full overflow-hidden">
                <div className="h-full rounded-full bg-[#F5B84B]" style={{ width: '4%' }} />
              </div>
              <span className="text-sm font-semibold text-[#F5B84B] w-16 text-right">$288</span>
            </div>

            <div className="flex items-center gap-4">
              <span className="w-40 text-sm text-gray-400 flex-shrink-0">Ominvo Free yr 1</span>
              <div className="flex-1 h-4 bg-white/10 rounded-full overflow-hidden">
                <div
                  className="h-full rounded-full bg-[#10b981] min-w-[4px]"
                  style={{ width: '0.5%' }}
                />
              </div>
              <span className="text-sm font-semibold text-emerald-400 w-16 text-right">$0</span>
            </div>

            <p className="text-xs text-gray-500 italic pt-2">
              Year-one costs include setup fees and required add-ons for comparable feature set.
            </p>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 5 — THREE REASONS */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              Three reasons single-location businesses choose Ominvo.
            </h2>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-5">
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
              <DollarSign size={24} className="text-[#F5B84B] mb-4" />
              <p className="text-white font-semibold text-sm mb-1.5">
                10x cheaper for the same core features
              </p>
              <p className="text-gray-500 text-sm leading-relaxed">
                Birdeye and Podium charge enterprise prices because they sell to enterprises. Ominvo is priced for a business with one location, one owner, and one Google Business Profile.
              </p>
            </div>

            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
              <Target size={24} className="text-[#F5B84B] mb-4" />
              <p className="text-white font-semibold text-sm mb-1.5">
                No features you'll never use
              </p>
              <p className="text-gray-500 text-sm leading-relaxed">
                No SMS inbox. No webchat. No payments. No social media scheduler. No listings manager. Just Google review management — alerts, AI replies, and analytics.
              </p>
            </div>

            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
              <Zap size={24} className="text-[#F5B84B] mb-4" />
              <p className="text-white font-semibold text-sm mb-1.5">
                Works in 5 minutes, not 5 days
              </p>
              <p className="text-gray-500 text-sm leading-relaxed">
                Birdeye onboarding involves a setup call and a $1,000 fee. Ominvo: sign up, connect your Google Business Profile, done. No sales call required.
              </p>
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 6 — WHO EACH TOOL IS FOR */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              Honest about who each tool is for.
            </h2>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            {/* Birdeye */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6 flex flex-col gap-4">
              <p className="text-white font-semibold text-lg">Birdeye</p>
              <span className="inline-flex w-fit items-center bg-amber-500/10 border border-amber-500/20 text-amber-400 text-xs font-semibold px-3 py-1 rounded-full">
                5+ locations
              </span>
              <p className="text-gray-400 text-sm leading-relaxed flex-1">
                Best for franchise operators, regional chains, and multi-location businesses with a dedicated marketing team. Overkill for a single location.
              </p>
              <a
                href="https://birdeye.com"
                target="_blank"
                rel="noopener noreferrer"
                className="text-xs text-gray-500 hover:text-gray-300 transition-colors"
              >
                birdeye.com →
              </a>
            </div>

            {/* Podium */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6 flex flex-col gap-4">
              <p className="text-white font-semibold text-lg">Podium</p>
              <span className="inline-flex w-fit items-center bg-amber-500/10 border border-amber-500/20 text-amber-400 text-xs font-semibold px-3 py-1 rounded-full">
                SMS-heavy businesses
              </span>
              <p className="text-gray-400 text-sm leading-relaxed flex-1">
                Best for auto dealerships, home services with inbound SMS leads, and businesses where text messaging is the primary customer channel.
              </p>
              <a
                href="https://www.podium.com"
                target="_blank"
                rel="noopener noreferrer"
                className="text-xs text-gray-500 hover:text-gray-300 transition-colors"
              >
                podium.com →
              </a>
            </div>

            {/* Ominvo */}
            <div className="bg-[#161616] border border-[#F5B84B]/30 rounded-2xl p-6 flex flex-col gap-4">
              <p className="text-[#F5B84B] font-semibold text-lg">Ominvo</p>
              <span className="inline-flex w-fit items-center bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs font-semibold px-3 py-1 rounded-full">
                Single-location small business
              </span>
              <p className="text-gray-400 text-sm leading-relaxed flex-1">
                Salons, restaurants, gyms, dental offices, med spas, auto services, home services. One location. Google reviews matter. Price matters.
              </p>
              <Link
                href="/waitlist"
                className="text-xs text-[#F5B84B] hover:text-[#e5a93b] transition-colors"
              >
                Join the waitlist →
              </Link>
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 7 — FINAL CTA */}
      <section className="px-4 sm:px-6 md:px-12 py-20 sm:py-28">
        <div className="max-w-3xl mx-auto text-center">
          <h2
            className="font-serif text-3xl sm:text-4xl md:text-5xl mb-5"
            style={GRADIENT_HEADING}
          >
            The math isn&apos;t close.
          </h2>
          <p className="text-gray-400 text-base sm:text-lg mb-10">
            Birdeye Growth: $349/mo per location plus setup. Ominvo GigaChad: $79/mo flat. Same competitor tracking. Same analytics. Same AI replies. One price, no contract.
          </p>
          <div className="flex flex-col sm:flex-row gap-3 justify-center mb-6">
            <Link
              href="/waitlist"
              className="inline-block bg-[#F5B84B] text-black rounded-full px-9 py-4 text-base font-bold hover:bg-[#e5a93b] transition-colors"
            >
              Join the waitlist
            </Link>
            <Link
              href="/pricing"
              className="inline-block border border-white/20 text-white rounded-full px-9 py-4 text-base font-medium hover:bg-white/5 transition-colors"
            >
              See pricing
            </Link>
          </div>
          <p className="text-xs text-gray-500">
            Or start free on the Noob plan — no credit card required.
          </p>
        </div>
      </section>

      <SiteFooter />
    </div>
  )
}
