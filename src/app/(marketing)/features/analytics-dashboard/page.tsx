import type { Metadata } from 'next'
import Link from 'next/link'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import SunEffect from '@/components/home/SunEffect'

export const metadata: Metadata = {
  title: 'Analytics Dashboard – Ominvo',
  description: 'Track your rating trend, response rate, and review velocity in one clean dashboard. Built for small business owners, not data analysts.',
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

export default function AnalyticsDashboardPage() {
  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      {/* SECTION 1 — HERO */}
      <section className="relative px-4 sm:px-6 md:px-12 pt-20 sm:pt-28 pb-16 sm:pb-20 overflow-hidden">
        <SunEffect />
        <div className="relative z-10 max-w-4xl mx-auto text-center">
          <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] font-medium mb-4">
            Analytics Dashboard
          </p>
          <h1
            className="font-serif text-4xl sm:text-5xl md:text-6xl leading-tight mb-6"
            style={GRADIENT_HEADING}
          >
            Stop guessing. Start knowing.
          </h1>
          <p className="text-gray-400 text-base sm:text-lg max-w-2xl mx-auto mb-8 leading-relaxed">
            Your Google rating is moving — up or down — right now. Ominvo shows you exactly where it stands, how fast it&apos;s changing, and what&apos;s driving it, in one dashboard built for people who run businesses, not spreadsheets.
          </p>
          <div className="flex flex-col sm:flex-row gap-3 justify-center mb-6">
            <Link
              href="/signup"
              className="inline-block bg-[#F5B84B] text-black rounded-full px-7 py-3.5 text-sm font-bold hover:bg-[#e5a93b] transition-colors"
            >
              Sign up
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
              Full dashboard on Chad and GigaChad · Competitor tracking on GigaChad only
            </span>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 2 — DASHBOARD MOCK */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-10">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">
              The product
            </p>
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              What you see the moment you log in.
            </h2>
            <p className="text-gray-500 text-sm mt-3">This is your actual dashboard — not a marketing mockup.</p>
          </div>

          {/* Dashboard mock wrapper */}
          <div className="rounded-2xl border border-white/[0.08] overflow-hidden max-w-5xl mx-auto bg-[#0A0A0A]">

            {/* Mock top nav bar */}
            <div className="flex items-center justify-between border-b border-white/[0.08] px-8 py-4">
              <span className="font-serif text-white text-base font-semibold tracking-tight">Ominvo</span>
              <div className="hidden sm:flex items-center gap-6">
                <span className="text-sm text-[#F5B84B] border-b border-[#F5B84B] pb-0.5 font-medium">Dashboard</span>
                <span className="text-sm text-gray-400">Reviews</span>
                <span className="text-sm text-gray-400">Settings</span>
              </div>
              <div className="flex items-center gap-3">
                <span className="text-xs text-gray-500 hidden sm:block">user@example.com</span>
                <span className="text-xs text-gray-300 border border-white/20 rounded-lg px-2.5 py-1">Logout</span>
              </div>
            </div>

            <div className="p-6 space-y-5">

              {/* Stats bar */}
              <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
                <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-5">
                  <div className="flex items-center gap-1.5 mb-1">
                    <span className="text-3xl font-serif text-white font-semibold">4.7</span>
                    <span className="text-[#F5B84B] text-base">★</span>
                  </div>
                  <p className="text-xs text-gray-400 mb-1.5">Average Rating</p>
                  <p className="text-xs text-emerald-400">↑ 0.2 this month</p>
                </div>
                <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-5">
                  <span className="text-3xl font-serif text-white font-semibold">8</span>
                  <p className="text-xs text-gray-400 mt-1 mb-1.5">Reviews This Month</p>
                  <p className="text-xs text-emerald-400">↑ 3 vs last month</p>
                </div>
                <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-5">
                  <span className="text-3xl font-serif text-white font-semibold">62%</span>
                  <p className="text-xs text-gray-400 mt-1 mb-1.5">Response Rate</p>
                  <p className="text-xs text-gray-500">5 of 8 replied</p>
                </div>
                <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-5">
                  <span className="text-3xl font-serif text-white font-semibold">3</span>
                  <p className="text-xs text-gray-400 mt-1 mb-1.5">Needs Reply</p>
                  <p className="text-xs text-amber-400">oldest is 3 days ago</p>
                </div>
              </div>

              {/* Platform tabs */}
              <div className="flex items-center gap-2 flex-wrap">
                <span className="bg-white text-black text-xs font-semibold rounded-full px-3.5 py-1.5">Google (8)</span>
                <span className="text-xs text-gray-500 border border-white/[0.08] rounded-full px-3.5 py-1.5">Facebook <span className="text-[10px] text-gray-600 ml-1">Soon</span></span>
                <span className="text-xs text-gray-500 border border-white/[0.08] rounded-full px-3.5 py-1.5">Trustpilot <span className="text-[10px] text-gray-600 ml-1">Soon</span></span>
                <span className="text-xs text-gray-600 border border-white/[0.06] rounded-full px-3.5 py-1.5">Approval Queue 🔒</span>
              </div>

              {/* Filter row */}
              <div className="flex items-center justify-between flex-wrap gap-3">
                <div className="flex items-center gap-2">
                  <span className="bg-white text-black text-xs font-semibold rounded-full px-3 py-1">All</span>
                  <span className="text-xs text-amber-400 border border-amber-400/30 bg-amber-400/10 rounded-full px-3 py-1">Needs Reply (3)</span>
                  <span className="text-xs text-gray-400 border border-white/[0.08] rounded-full px-3 py-1">Replied</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <span className="text-xs text-[#F5B84B] border border-[#F5B84B]/40 bg-[#F5B84B]/10 rounded-full px-3 py-1 font-medium">All</span>
                  <span className="text-xs text-gray-500 border border-white/[0.08] rounded-full px-3 py-1">1–3★ only</span>
                </div>
              </div>

              {/* Tone row */}
              <div className="flex items-center gap-2 flex-wrap">
                <span className="text-xs text-gray-500 mr-1">Reply tone:</span>
                <span className="bg-[#F5B84B] text-black text-xs font-semibold rounded-full px-3 py-1">Professional</span>
                <span className="text-xs text-gray-400 border border-white/[0.08] rounded-full px-3 py-1">Friendly</span>
                <span className="text-xs text-gray-400 border border-white/[0.08] rounded-full px-3 py-1">Apologetic</span>
                <span className="text-xs text-gray-400 border border-white/[0.08] rounded-full px-3 py-1">Concise</span>
              </div>

              {/* Review cards */}
              <div className="space-y-3">

                {/* Card 1 — Sarah Mitchell, 5★, Replied */}
                <div className="bg-white/5 rounded-2xl p-5 border border-white/10">
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex items-center gap-3">
                      <div className="w-9 h-9 rounded-full bg-violet-600 flex items-center justify-center flex-shrink-0">
                        <span className="text-xs font-bold text-white">SM</span>
                      </div>
                      <div>
                        <p className="text-sm font-semibold text-white">Sarah Mitchell</p>
                        <div className="flex items-center gap-1.5 mt-0.5">
                          <span className="text-[#F5B84B] text-xs">★★★★★</span>
                          <span className="text-xs text-gray-500">2 days ago</span>
                        </div>
                      </div>
                    </div>
                    <span className="text-[10px] font-semibold text-emerald-400 bg-emerald-400/10 border border-emerald-400/20 px-2 py-0.5 rounded-full">Replied</span>
                  </div>
                  <p className="text-sm text-gray-300 leading-relaxed">Absolutely love this place! The staff is incredibly warm and the results were amazing. Will definitely be coming back.</p>
                </div>

                {/* Card 2 — James Kowalski, 2★, Needs Reply */}
                <div className="bg-white/5 rounded-2xl p-5 border border-white/10 border-l-[3px] border-l-[#F5B84B]">
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex items-center gap-3">
                      <div className="w-9 h-9 rounded-full bg-sky-600 flex items-center justify-center flex-shrink-0">
                        <span className="text-xs font-bold text-white">JK</span>
                      </div>
                      <div>
                        <p className="text-sm font-semibold text-white">James Kowalski</p>
                        <div className="flex items-center gap-1.5 mt-0.5">
                          <span className="text-gray-400 text-xs">★★</span><span className="text-gray-600 text-xs">★★★</span>
                          <span className="text-xs text-gray-500">3 days ago</span>
                        </div>
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="text-[10px] font-semibold text-amber-400 border border-amber-400/20 bg-amber-400/10 px-2 py-0.5 rounded-full">⏱ Respond now</span>
                      <span className="text-[10px] font-semibold text-amber-400 bg-amber-400/10 border border-amber-400/20 px-2 py-0.5 rounded-full">Needs Reply</span>
                    </div>
                  </div>
                  <p className="text-sm text-gray-300 leading-relaxed">Waited 45 minutes past my appointment. The service itself was okay but the time management needs serious work.</p>
                  <div className="mt-3 flex justify-end">
                    <span className="text-[11px] font-semibold text-white border border-white/20 rounded-full px-3 py-1 cursor-pointer hover:bg-white/5">Draft AI Reply</span>
                  </div>
                </div>

                {/* Card 3 — Rachel Burns, 1★, Needs Reply, Overdue */}
                <div className="bg-white/5 rounded-2xl p-5 border border-white/10 border-l-[3px] border-l-rose-500">
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex items-center gap-3">
                      <div className="w-9 h-9 rounded-full bg-rose-600 flex items-center justify-center flex-shrink-0">
                        <span className="text-xs font-bold text-white">RB</span>
                      </div>
                      <div>
                        <p className="text-sm font-semibold text-white">Rachel Burns</p>
                        <div className="flex items-center gap-1.5 mt-0.5">
                          <span className="text-rose-400 text-xs">★</span><span className="text-gray-600 text-xs">★★★★</span>
                          <span className="text-xs text-gray-500">8 days ago</span>
                        </div>
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="text-[10px] font-semibold text-rose-400 border border-rose-400/20 bg-rose-400/10 px-2 py-0.5 rounded-full">Overdue</span>
                      <span className="text-[10px] font-semibold text-amber-400 bg-amber-400/10 border border-amber-400/20 px-2 py-0.5 rounded-full">Needs Reply</span>
                    </div>
                  </div>
                  <p className="text-sm text-gray-300 leading-relaxed">Very disappointed. My appointment was cancelled last minute with no explanation. Won&apos;t be returning.</p>
                  <div className="mt-3 flex justify-end">
                    <span className="text-[11px] font-semibold text-white border border-white/20 rounded-full px-3 py-1 cursor-pointer hover:bg-white/5">Draft AI Reply</span>
                  </div>
                </div>

                {/* Card 4 — Marcus Webb, 5★, Replied */}
                <div className="bg-white/5 rounded-2xl p-5 border border-white/10">
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex items-center gap-3">
                      <div className="w-9 h-9 rounded-full bg-emerald-600 flex items-center justify-center flex-shrink-0">
                        <span className="text-xs font-bold text-white">MW</span>
                      </div>
                      <div>
                        <p className="text-sm font-semibold text-white">Marcus Webb</p>
                        <div className="flex items-center gap-1.5 mt-0.5">
                          <span className="text-[#F5B84B] text-xs">★★★★★</span>
                          <span className="text-xs text-gray-500">14 days ago</span>
                        </div>
                      </div>
                    </div>
                    <span className="text-[10px] font-semibold text-emerald-400 bg-emerald-400/10 border border-emerald-400/20 px-2 py-0.5 rounded-full">Replied</span>
                  </div>
                  <p className="text-sm text-gray-300 leading-relaxed">Phenomenal service as always! They really go above and beyond for their customers.</p>
                </div>

              </div>
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 3 — RATING TREND EXPLAINER */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-5xl mx-auto">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
            <div>
              <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] font-medium mb-4">
                Rating Trend
              </p>
              <h2 className="font-serif text-3xl sm:text-4xl mb-6" style={GRADIENT_HEADING}>
                Is your rating climbing or sliding? Now you&apos;ll know.
              </h2>
              <div className="space-y-4 text-gray-400 text-sm sm:text-base leading-relaxed">
                <p>
                  Most business owners check their Google rating once in a while and hope it went up. That&apos;s not a strategy.
                </p>
                <p>
                  Ominvo tracks your rating week by week. You see the direction of travel, not just the current number. A 4.6 that was 4.4 three months ago tells a very different story than a 4.6 that was 4.8.
                </p>
                <p>
                  The trend line is the thing. It tells you whether your recent operational changes are actually showing up in how customers feel, before you lose the rating you worked years to build.
                </p>
              </div>
            </div>

            {/* Trend chart mock */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
              <div className="flex items-center justify-between mb-4">
                <p className="text-[10px] uppercase tracking-[0.16em] text-gray-500">Rating Trend — Last 6 Months</p>
                <span className="text-xs font-semibold text-[#F5B84B] bg-[#F5B84B]/10 border border-[#F5B84B]/20 px-2.5 py-1 rounded-full">4.7 ★</span>
              </div>
              <div className="flex gap-2">
                {/* Y axis */}
                <div className="flex flex-col justify-between text-[10px] text-gray-600 text-right pr-2 py-1" style={{ minWidth: '2rem' }}>
                  <span>5.0</span>
                  <span>4.8</span>
                  <span>4.6</span>
                  <span>4.4</span>
                  <span>4.2</span>
                </div>
                {/* Chart area */}
                <div className="flex-1">
                  <svg viewBox="0 0 300 120" className="w-full h-32" preserveAspectRatio="none">
                    {/* Grid lines */}
                    <line x1="0" y1="0" x2="300" y2="0" stroke="#ffffff10" strokeWidth="1" />
                    <line x1="0" y1="30" x2="300" y2="30" stroke="#ffffff10" strokeWidth="1" />
                    <line x1="0" y1="60" x2="300" y2="60" stroke="#ffffff10" strokeWidth="1" />
                    <line x1="0" y1="90" x2="300" y2="90" stroke="#ffffff10" strokeWidth="1" />
                    <line x1="0" y1="120" x2="300" y2="120" stroke="#ffffff10" strokeWidth="1" />
                    {/* Trend line: 4.3→4.4→4.5→4.5→4.6→4.7 mapped to y (5.0=0, 4.2=120, range=0.8, scale=150px) */}
                    {/* y = (5.0 - value) / 0.8 * 120 */}
                    {/* 4.3 → 105, 4.4 → 90, 4.5 → 75, 4.5 → 75, 4.6 → 60, 4.7 → 45 */}
                    <polyline
                      points="10,105 70,90 130,75 190,75 250,60 290,45"
                      fill="none"
                      stroke="#F5B84B"
                      strokeWidth="2.5"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    />
                    {/* Data point circles */}
                    <circle cx="10" cy="105" r="4" fill="#F5B84B" />
                    <circle cx="70" cy="90" r="4" fill="#F5B84B" />
                    <circle cx="130" cy="75" r="4" fill="#F5B84B" />
                    <circle cx="190" cy="75" r="4" fill="#F5B84B" />
                    <circle cx="250" cy="60" r="4" fill="#F5B84B" />
                    <circle cx="290" cy="45" r="4" fill="#F5B84B" />
                  </svg>
                  {/* X axis labels */}
                  <div className="flex justify-between text-[10px] text-gray-600 mt-1 px-0">
                    <span>Jan</span>
                    <span>Feb</span>
                    <span>Mar</span>
                    <span>Apr</span>
                    <span>May</span>
                    <span>Jun</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 4 — RESPONSE RATE EXPLAINER */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">

            {/* Response rate mock */}
            <div className="grid grid-cols-2 gap-4 order-2 lg:order-1">
              <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
                <p className="text-4xl font-serif text-white font-semibold mb-1">62%</p>
                <p className="text-xs text-gray-400 mb-4">Response Rate This Month</p>
                <div className="w-full h-2 bg-white/10 rounded-full overflow-hidden mb-3">
                  <div className="h-full bg-[#F5B84B] rounded-full" style={{ width: '62%' }} />
                </div>
                <p className="text-xs text-gray-500">5 of 8 reviews replied</p>
              </div>
              <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
                <p className="text-4xl font-serif text-amber-400 font-semibold mb-1">38%</p>
                <p className="text-xs text-gray-400 mb-4">Not Yet Replied</p>
                <p className="text-xs text-gray-500 mb-3">3 reviews waiting · oldest 8 days ago</p>
                <span className="inline-flex items-center text-[10px] font-semibold text-amber-400 bg-amber-400/10 border border-amber-400/20 px-2 py-0.5 rounded-full">Reputation risk</span>
              </div>
            </div>

            <div className="order-1 lg:order-2">
              <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] font-medium mb-4">
                Response Rate
              </p>
              <h2 className="font-serif text-3xl sm:text-4xl mb-6" style={GRADIENT_HEADING}>
                Google notices when you reply. So do customers.
              </h2>
              <div className="space-y-4 text-gray-400 text-sm sm:text-base leading-relaxed">
                <p>
                  Google&apos;s own documentation says responding to reviews is a factor in local search ranking. It doesn&apos;t specify the weight — but independent studies consistently show businesses that respond rank higher in the local pack.
                </p>
                <p>
                  The more important signal is the one customers send when they read your responses. A business that replies to a 1-star review with a calm, professional response looks more trustworthy than one that ignores it. That&apos;s not a guess — that&apos;s publicly available consumer behavior research.
                </p>
                <p>
                  Ominvo shows you your response rate as a percentage. Not a vague &quot;you should reply more&quot; nudge. An actual number: you&apos;ve replied to 62% of your reviews this month. The 38% gap is where reputation risk lives.
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 5 — REVIEW VELOCITY EXPLAINER */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-5xl mx-auto">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
            <div>
              <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] font-medium mb-4">
                Review Velocity
              </p>
              <h2 className="font-serif text-3xl sm:text-4xl mb-6" style={GRADIENT_HEADING}>
                More reviews per week means your rating updates faster — in either direction.
              </h2>
              <div className="space-y-4 text-gray-400 text-sm sm:text-base leading-relaxed">
                <p>
                  Review velocity is how many new reviews you&apos;re getting per week or month. It matters because your Google rating is a rolling average. If you&apos;re getting 2 reviews a month, one bad one moves your rating more than if you&apos;re getting 20.
                </p>
                <p>
                  Velocity also tells you whether campaigns are working. If you just sent a post-service text asking for reviews and your weekly count jumps from 2 to 9, that campaign worked. Ominvo shows you the number so you don&apos;t have to guess.
                </p>
                <p>
                  For businesses actively trying to build their rating, velocity is the leading indicator. Rating trend is the lagging one. You need both.
                </p>
              </div>
            </div>

            {/* Velocity bar chart mock */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6 max-w-2xl mx-auto w-full">
              <p className="text-[10px] uppercase tracking-[0.16em] text-gray-500 mb-5">Weekly Review Volume</p>
              <div className="flex gap-2">
                {/* Y axis */}
                <div className="flex flex-col justify-between text-[10px] text-gray-600 text-right pr-2" style={{ minWidth: '1.5rem' }}>
                  <span>9</span>
                  <span>6</span>
                  <span>3</span>
                  <span>0</span>
                </div>
                {/* Bars area */}
                <div className="flex-1">
                  {/* Campaign callout positioned above last 2 bars */}
                  <div className="flex justify-end mb-2 pr-0" style={{ paddingRight: '3%' }}>
                    <span className="text-[10px] font-semibold text-[#F5B84B] bg-[#F5B84B]/10 border border-[#F5B84B]/20 px-2 py-0.5 rounded-full">↓ Campaign launched</span>
                  </div>
                  {/* Bars: heights for 2,3,2,4,3,7,9,8 reviews (max=9) */}
                  <div className="flex items-end gap-1.5 h-28">
                    {[2, 3, 2, 4, 3, 7, 9, 8].map((val, i) => (
                      <div key={i} className="flex-1 flex items-end">
                        <div
                          className="w-full bg-[#F5B84B] rounded-t-sm"
                          style={{ height: `${(val / 9) * 100}%` }}
                        />
                      </div>
                    ))}
                  </div>
                  {/* X labels */}
                  <div className="flex gap-1.5 mt-1.5">
                    {['W1','W2','W3','W4','W5','W6','W7','W8'].map(w => (
                      <div key={w} className="flex-1 text-center text-[9px] text-gray-600">{w}</div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 6 — STAR DISTRIBUTION EXPLAINER */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">

            {/* Star distribution mock */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6 max-w-2xl mx-auto w-full order-2 lg:order-1">
              <p className="text-[10px] uppercase tracking-[0.16em] text-gray-500 mb-5">Star Distribution</p>
              <div className="space-y-3">
                {[
                  { stars: 5, color: '#F5B84B', barColor: 'bg-[#F5B84B]', width: '78%', count: '47 reviews · 78%' },
                  { stars: 4, color: '#F5B84B', barColor: 'bg-[#F5B84B]/60', width: '12%', count: '7 reviews · 12%' },
                  { stars: 3, color: '#6b7280', barColor: 'bg-gray-500', width: '5%', count: '3 reviews · 5%' },
                  { stars: 2, color: '#6b7280', barColor: 'bg-gray-600', width: '3%', count: '2 reviews · 3%' },
                  { stars: 1, color: '#f43f5e', barColor: 'bg-rose-500', width: '2%', count: '1 review · 2%' },
                ].map(({ stars, color, barColor, width, count }) => (
                  <div key={stars} className="flex items-center gap-3">
                    <div className="flex items-center gap-0.5 w-16 flex-shrink-0">
                      {Array.from({ length: stars }).map((_, i) => (
                        <span key={i} style={{ color }} className="text-xs">★</span>
                      ))}
                      {Array.from({ length: 5 - stars }).map((_, i) => (
                        <span key={i} className="text-xs text-gray-700">★</span>
                      ))}
                    </div>
                    <div className="flex-1 h-2 bg-white/10 rounded-full overflow-hidden">
                      <div className={`h-full rounded-full ${barColor}`} style={{ width }} />
                    </div>
                    <span className="text-[10px] text-gray-500 w-28 text-right flex-shrink-0">{count}</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="order-1 lg:order-2">
              <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] font-medium mb-4">
                Star Distribution
              </p>
              <h2 className="font-serif text-3xl sm:text-4xl mb-6" style={GRADIENT_HEADING}>
                A 4.6 average hides a lot. See the full breakdown.
              </h2>
              <div className="space-y-4 text-gray-400 text-sm sm:text-base leading-relaxed">
                <p>
                  A 4.6 rating made of 90% five-star reviews and 5% one-star reviews is a very different business than a 4.6 made of mostly 3s and 4s. The average looks identical. The story underneath is completely different.
                </p>
                <p>
                  Ominvo shows you the exact count and percentage for each star level. You see where the bulk of your reviews are clustering and whether you have a long tail of 1-stars that need attention.
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 7 — TIER COMPARISON */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="font-serif text-3xl sm:text-4xl mb-3" style={GRADIENT_HEADING}>
              What you get on each plan.
            </h2>
            <p className="text-gray-500 text-sm">Every plan sees something. Not every plan sees everything.</p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">

            {/* Noob */}
            <div className="bg-[#111111] border border-white/[0.08] rounded-2xl p-8 flex flex-col">
              <div className="mb-6">
                <div className="flex items-center justify-between mb-1">
                  <p className="font-serif text-xl text-gray-400">Noob</p>
                  <span className="text-xs text-gray-500 border border-white/10 rounded-full px-2.5 py-0.5">Free</span>
                </div>
                <p className="text-xs text-gray-600 mt-1">Basic visibility. No trends.</p>
              </div>
              <ul className="space-y-2.5 flex-1 mb-8">
                {[
                  { label: 'Total review count', included: true },
                  { label: 'Current average rating (number only)', included: true },
                  { label: '5 AI reply drafts/month', included: true },
                  { label: 'Rating trend', included: false },
                  { label: 'Response rate', included: false },
                  { label: 'Review velocity', included: false },
                  { label: 'Star distribution', included: false },
                  { label: 'Competitor tracking', included: false },
                ].map(({ label, included }) => (
                  <li key={label} className="flex items-start gap-2.5">
                    <span className={`text-xs mt-0.5 flex-shrink-0 ${included ? 'text-gray-400' : 'text-gray-700'}`}>
                      {included ? '✓' : '—'}
                    </span>
                    <span className={`text-sm ${included ? 'text-gray-400' : 'text-gray-700'}`}>{label}</span>
                  </li>
                ))}
              </ul>
              <Link
                href="/pricing"
                className="block text-center border border-white/20 text-gray-400 rounded-full px-5 py-2.5 text-sm font-medium hover:bg-white/5 transition-colors"
              >
                Start free
              </Link>
            </div>

            {/* Chad */}
            <div className="bg-[#161616] border border-[#F5B84B]/30 rounded-2xl p-8 flex flex-col relative">
              <div className="absolute -top-3 right-6">
                <span className="text-[10px] font-bold text-black bg-[#F5B84B] rounded-full px-3 py-1">Most popular</span>
              </div>
              <div className="mb-6">
                <div className="flex items-center justify-between mb-1">
                  <p className="font-serif text-xl text-[#F5B84B]">Chad</p>
                  <span className="text-xs text-[#F5B84B] border border-[#F5B84B]/30 bg-[#F5B84B]/10 rounded-full px-2.5 py-0.5">$24/mo</span>
                </div>
                <p className="text-xs text-gray-500 mt-1">Full analytics dashboard.</p>
              </div>
              <ul className="space-y-2.5 flex-1 mb-8">
                {[
                  { label: 'Everything in Noob', included: true },
                  { label: 'Rating trend (6-month chart)', included: true },
                  { label: 'Response rate %', included: true },
                  { label: 'Review velocity (weekly)', included: true },
                  { label: 'Star distribution breakdown', included: true },
                  { label: 'Unlimited AI reply drafts', included: true },
                  { label: 'Instant email alerts', included: true },
                  { label: 'Competitor tracking', included: false },
                ].map(({ label, included }) => (
                  <li key={label} className="flex items-start gap-2.5">
                    <span className={`text-xs mt-0.5 flex-shrink-0 ${included ? 'text-[#F5B84B]' : 'text-gray-700'}`}>
                      {included ? '✓' : '—'}
                    </span>
                    <span className={`text-sm ${included ? 'text-gray-300' : 'text-gray-700'}`}>{label}</span>
                  </li>
                ))}
              </ul>
              <Link
                href="/pricing"
                className="block text-center bg-[#F5B84B] text-black rounded-full px-5 py-2.5 text-sm font-bold hover:bg-[#e5a93b] transition-colors"
              >
                Get Chad
              </Link>
            </div>

            {/* GigaChad */}
            <div className="bg-[#161616] border border-white/[0.15] rounded-2xl p-8 flex flex-col">
              <div className="mb-6">
                <div className="flex items-center justify-between mb-1">
                  <p className="font-serif text-xl text-white">GigaChad</p>
                  <span className="text-xs text-white border border-white/20 rounded-full px-2.5 py-0.5">$79/mo</span>
                </div>
                <p className="text-xs text-gray-500 mt-1">Own your market.</p>
              </div>
              <ul className="space-y-2.5 flex-1 mb-8">
                {[
                  { label: 'Everything in Chad' },
                  { label: 'Competitor tracking (nearby businesses)' },
                  { label: 'Competitor rating trend' },
                  { label: 'Voice learning for AI replies' },
                  { label: 'Approval queue' },
                  { label: 'Advanced filters' },
                ].map(({ label }) => (
                  <li key={label} className="flex items-start gap-2.5">
                    <span className="text-xs mt-0.5 flex-shrink-0 text-white">✓</span>
                    <span className="text-sm text-gray-300">{label}</span>
                  </li>
                ))}
              </ul>
              <Link
                href="/pricing"
                className="block text-center bg-white text-black rounded-full px-5 py-2.5 text-sm font-bold hover:bg-gray-100 transition-colors"
              >
                Get GigaChad
              </Link>
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 8 — COMPETITOR TRACKING */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-10">
            <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] font-medium mb-4">
              GigaChad Only
            </p>
            <h2 className="font-serif text-3xl sm:text-4xl mb-6 max-w-2xl mx-auto" style={GRADIENT_HEADING}>
              See how you compare to the businesses competing for the same customers.
            </h2>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-start">
            <div className="space-y-4 text-gray-400 text-sm sm:text-base leading-relaxed">
              <p>
                Every review your competitor gets is public. Their rating, their trend, whether they&apos;re responding — all visible to anyone who looks. Ominvo pulls that data and puts it next to yours so you don&apos;t have to manually check five Google Maps listings every week.
              </p>
              <p>
                Competitor tracking is a GigaChad feature because it requires significantly more data processing per account. If you&apos;re running a business where local rank matters — and if you&apos;re reading this, it does — this is the feature that pays for itself.
              </p>
            </div>

            {/* Competitor table mock */}
            <div className="bg-[#161616] border border-[#F5B84B]/20 rounded-2xl p-6 max-w-3xl mx-auto w-full">
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-white/[0.06]">
                      <th className="text-left px-3 py-2.5 text-[10px] uppercase tracking-[0.14em] text-gray-500 font-medium">Business</th>
                      <th className="text-left px-3 py-2.5 text-[10px] uppercase tracking-[0.14em] text-gray-500 font-medium">Rating</th>
                      <th className="text-left px-3 py-2.5 text-[10px] uppercase tracking-[0.14em] text-gray-500 font-medium">Trend</th>
                      <th className="text-left px-3 py-2.5 text-[10px] uppercase tracking-[0.14em] text-gray-500 font-medium">Reviews/mo</th>
                      <th className="text-left px-3 py-2.5 text-[10px] uppercase tracking-[0.14em] text-gray-500 font-medium">Response</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr className="border-b border-white/[0.06] bg-[#F5B84B]/[0.04]">
                      <td className="px-3 py-3 font-semibold text-[#F5B84B]">Your Business</td>
                      <td className="px-3 py-3 text-[#F5B84B]">4.7 ★</td>
                      <td className="px-3 py-3 text-emerald-400">↑ +0.2</td>
                      <td className="px-3 py-3 text-gray-300">8</td>
                      <td className="px-3 py-3 text-gray-300">62%</td>
                    </tr>
                    <tr className="border-b border-white/[0.06]">
                      <td className="px-3 py-3 text-gray-400">Bella&apos;s Hair Studio</td>
                      <td className="px-3 py-3 text-gray-400">4.4 ★</td>
                      <td className="px-3 py-3 text-gray-500">→ flat</td>
                      <td className="px-3 py-3 text-gray-400">5</td>
                      <td className="px-3 py-3 text-gray-400">20%</td>
                    </tr>
                    <tr className="border-b border-white/[0.06]">
                      <td className="px-3 py-3 text-gray-400">The Style Room</td>
                      <td className="px-3 py-3 text-gray-400">4.8 ★</td>
                      <td className="px-3 py-3 text-emerald-400">↑ +0.1</td>
                      <td className="px-3 py-3 text-gray-400">12</td>
                      <td className="px-3 py-3 text-gray-400">75%</td>
                    </tr>
                    <tr>
                      <td className="px-3 py-3 text-gray-400">Premier Cuts</td>
                      <td className="px-3 py-3 text-gray-400">4.2 ★</td>
                      <td className="px-3 py-3 text-rose-400">↓ -0.3</td>
                      <td className="px-3 py-3 text-gray-400">3</td>
                      <td className="px-3 py-3 text-gray-400">0%</td>
                    </tr>
                  </tbody>
                </table>
              </div>
              <p className="text-xs text-gray-600 mt-4 pt-4 border-t border-white/[0.06]">
                🔒 Available on GigaChad · <Link href="/pricing" className="text-[#F5B84B] hover:underline">Upgrade at /pricing</Link>
              </p>
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 9 — WHY THIS EXISTS */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-3xl mx-auto">
          <h2 className="font-serif text-3xl sm:text-4xl mb-10" style={GRADIENT_HEADING}>
            Why we built the analytics dashboard.
          </h2>

          <div className="space-y-8 text-gray-400 text-sm sm:text-base leading-relaxed">
            <div>
              <p className="text-white font-semibold text-base mb-3">The dashboard most tools show you is vanity.</p>
              <p>
                Most review management products show you a big number — your average rating — and a list of reviews. That&apos;s it. You&apos;re supposed to draw your own conclusions about whether things are getting better or worse. You can&apos;t. Not from a single number.
              </p>
            </div>

            <div>
              <p className="text-white font-semibold text-base mb-3">Direction matters more than position.</p>
              <p>
                A 4.6 you&apos;ve held for two years is less interesting than a 4.3 that&apos;s been climbing for six months. The climb tells you something real is changing — operations, service, staff. The static 4.6 might be one bad week away from starting a slide you won&apos;t notice for 60 days. Ominvo is built around trend, not snapshot.
              </p>
            </div>

            <div>
              <p className="text-white font-semibold text-base mb-3">Response rate is an underrated lever.</p>
              <p>
                Most business owners focus entirely on getting more reviews. That&apos;s correct — volume matters. But the response rate is a lever you can pull immediately, without waiting for customers to write anything. Replying to what you already have, systematically, moves your local ranking. It also changes the first impression for every customer who reads your reviews before deciding whether to call. Ominvo makes it easy to see the gap and close it.
              </p>
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 10 — FINAL CTA */}
      <section className="px-4 sm:px-6 md:px-12 py-20 sm:py-28">
        <div className="max-w-3xl mx-auto text-center">
          <h2
            className="font-serif text-3xl sm:text-4xl md:text-5xl mb-5"
            style={GRADIENT_HEADING}
          >
            Your rating is moving right now. Find out which direction.
          </h2>
          <p className="text-gray-400 text-base sm:text-lg mb-10">
            Try it on your own Google reviews — free plan, no card. More platforms coming.
          </p>
          <Link
            href="/signup"
            className="inline-block bg-[#F5B84B] text-black rounded-full px-9 py-4 text-sm font-bold hover:bg-[#e5a93b] transition-colors mb-5"
          >
            Sign up
          </Link>
          <div>
            <Link
              href="/pricing"
              className="text-sm text-gray-500 hover:text-gray-300 transition-colors"
            >
              See full pricing →
            </Link>
          </div>
        </div>
      </section>

      <SiteFooter />
    </div>
  )
}
