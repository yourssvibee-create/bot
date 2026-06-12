import type { Metadata } from 'next'
import Link from 'next/link'
import React from 'react'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'

export const metadata: Metadata = {
  title: 'How It Works — Ominvo',
  description: 'Everything Ominvo does, how it works, and what you get on each plan. Detailed walkthrough of every dashboard section, setting, and feature — for Noob, Chad, and GigaChad.',
}

const GRADIENT_HEADING = {
  background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)',
  WebkitBackgroundClip: 'text' as const,
  backgroundClip: 'text' as const,
  color: 'transparent' as const,
}

const NAV_ITEMS = [
  { id: 'how-it-works',   label: 'How it works' },
  { id: 'noob',           label: 'Noob — free' },
  { id: 'chad',           label: 'Chad — $24/mo' },
  { id: 'gigachad',       label: 'GigaChad — $79/mo' },
  { id: 'compare',        label: 'Compare all plans' },
  { id: 'platforms',      label: 'Platforms' },
  { id: 'get-started',    label: 'Get started' },
]

export default function HowItWorksPage() {
  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      {/* HERO */}
      <section className="relative px-4 sm:px-6 md:px-12 pt-16 pb-10 border-b border-white/[0.06]">
        <div className="max-w-4xl">
          <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] font-medium mb-3">How It Works</p>
          <h1 className="font-serif text-4xl sm:text-5xl leading-tight mb-4" style={GRADIENT_HEADING}>
            Everything Ominvo does. Nothing hidden.
          </h1>
          <p className="text-gray-400 text-base max-w-2xl leading-relaxed">
            This page walks you through the full product — every dashboard panel, every setting, and exactly what each plan includes. Use the sidebar to jump to what you need.
          </p>
        </div>
      </section>

      {/* MAIN LAYOUT — sidebar + content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 md:px-10 py-10">
        <div className="flex gap-10 items-start">

          {/* SIDEBAR */}
          <aside className="hidden md:block w-52 flex-shrink-0 sticky top-24 max-h-[calc(100vh-8rem)] overflow-y-auto">
            <p className="text-[11px] uppercase tracking-wide text-gray-500 font-semibold mb-3 px-3">On this page</p>
            <nav className="space-y-0.5">
              {NAV_ITEMS.map(item => (
                <a
                  key={item.id}
                  href={`#${item.id}`}
                  className="block text-sm px-3 py-1.5 rounded-md text-gray-400 hover:text-white hover:bg-white/[0.04] transition-colors"
                >
                  {item.label}
                </a>
              ))}
            </nav>
            <div className="mt-8 px-3">
              <Link
                href="/waitlist"
                className="block w-full text-center bg-[#F5B84B] text-black rounded-full px-4 py-2 text-xs font-bold hover:bg-[#e5a93b] transition-colors"
              >
                Join waitlist
              </Link>
            </div>
          </aside>

          {/* CONTENT */}
          <main className="flex-1 min-w-0 space-y-20">

            {/* ── SECTION: HOW IT WORKS ── */}
            <section id="how-it-works">
              <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-2">The flow</p>
              <h2 className="font-serif text-3xl mb-4" style={GRADIENT_HEADING}>From review to reply in three steps.</h2>
              <p className="text-gray-400 text-sm leading-relaxed mb-8 max-w-2xl">
                Ominvo connects to your Google Business Profile via the official API. Every new review flows in automatically, triggers an alert (on paid plans), and gets an AI-drafted reply ready for your approval. Here is exactly how that works.
              </p>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {[
                  { num: '1', title: 'Connect Google Business Profile', body: 'You authorise Ominvo to read your Google reviews via official OAuth. Your Google credentials are never stored on Ominvo servers. The connection takes under 60 seconds and can be revoked anytime from your Google account.' },
                  { num: '2', title: 'Reviews land in your dashboard', body: 'The moment Google notifies us of a new review, it appears in your review feed. On Chad and GigaChad, you also get an email alert — within seconds — with the star rating, reviewer name, and review excerpt.' },
                  { num: '3', title: 'Reply with AI or write your own', body: 'Every review gets an AI-drafted reply tailored to your business name and the review content. Edit it, approve it, or ignore it. Nothing posts to Google without your explicit action.' },
                ].map(s => (
                  <div key={s.num} className="bg-[#161616] border border-white/[0.10] rounded-2xl p-6">
                    <div className="w-9 h-9 rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/25 flex items-center justify-center mb-4">
                      <span className="text-[#F5B84B] font-serif">{s.num}</span>
                    </div>
                    <p className="text-white font-semibold text-sm mb-2">{s.title}</p>
                    <p className="text-gray-500 text-sm leading-relaxed">{s.body}</p>
                  </div>
                ))}
              </div>
            </section>

            {/* ── SECTION: NOOB ── */}
            <section id="noob">
              <div className="flex items-start justify-between mb-2 flex-wrap gap-3">
                <div>
                  <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-1">Noob</p>
                  <h2 className="font-serif text-3xl text-white">Free forever.</h2>
                </div>
                <span className="bg-white/[0.06] border border-white/10 text-gray-300 text-sm font-semibold px-4 py-1.5 rounded-full">$0 / month</span>
              </div>
              <p className="text-gray-400 text-sm leading-relaxed mb-8 max-w-2xl">
                The Noob plan gives you a working dashboard with up to 10 reviews per month and 5 AI reply drafts. No credit card. No time limit. It is the full product with training wheels — enough to see how Ominvo works before you decide to upgrade.
              </p>

              {/* NOOB DASHBOARD MOCKUP */}
              <div className="bg-[#111111] border border-white/[0.08] rounded-2xl overflow-hidden mb-6">
                <div className="bg-[#0d0d0d] border-b border-white/[0.06] px-5 py-3 flex items-center gap-2">
                  <div className="w-2.5 h-2.5 rounded-full bg-white/10" />
                  <div className="w-2.5 h-2.5 rounded-full bg-white/10" />
                  <div className="w-2.5 h-2.5 rounded-full bg-white/10" />
                  <span className="ml-3 text-xs text-gray-500 font-mono">ominvo.com/dashboard — Noob plan</span>
                </div>
                <div className="p-5 space-y-4">

                  {/* Stats bar */}
                  <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
                    {[
                      { label: 'Total Reviews', value: '8', sub: '↑ 2 this month', subColor: 'text-emerald-400' },
                      { label: 'Last Review', value: '★★★★★', sub: '2 days ago · Google', subColor: 'text-gray-500' },
                      { label: 'Response Timer', value: 'Overdue', sub: 'James Kowalski · 3d', subColor: 'text-red-400', valueColor: 'text-red-400 text-xs font-semibold' },
                      { label: 'Average Rating', value: '4.1 ★', sub: '↓ 0.2 this month', subColor: 'text-red-400' },
                    ].map(card => (
                      <div key={card.label} className="bg-white/[0.04] border border-white/[0.08] rounded-xl px-4 py-4">
                        <p className="text-[10px] uppercase tracking-widest text-gray-500 mb-2">{card.label}</p>
                        <p className={`font-bold mb-1 ${card.valueColor ?? 'text-white text-2xl'}`}>{card.value}</p>
                        <p className={`text-[11px] ${card.subColor}`}>{card.sub}</p>
                      </div>
                    ))}
                  </div>

                  {/* Review feed — 3 sample rows */}
                  <div className="bg-white/[0.03] border border-white/[0.07] rounded-xl overflow-hidden">
                    <div className="px-4 py-3 border-b border-white/[0.06] flex items-center justify-between">
                      <p className="text-xs font-semibold text-white">Review Feed</p>
                      <span className="text-[10px] text-gray-500">Showing 8 of 10 / month</span>
                    </div>
                    {[
                      { name: 'Sarah Mitchell', stars: 5, text: 'Absolutely love this place! The staff is incredibly warm...', time: '2d ago', replied: true },
                      { name: 'James Kowalski', stars: 2, text: 'Waited 45 minutes past my appointment. The service itself was okay...', time: '3d ago', replied: false },
                      { name: 'Emily Carter',   stars: 5, text: "Best salon experience I've had. Clean, professional...", time: '5d ago', replied: true },
                    ].map((r, i) => (
                      <div key={i} className={`px-4 py-3 flex items-start gap-3 ${i < 2 ? 'border-b border-white/[0.05]' : ''}`}>
                        <div className="w-7 h-7 rounded-full bg-white/10 flex items-center justify-center flex-shrink-0 text-[10px] text-gray-400 font-semibold">
                          {r.name.split(' ').map(n => n[0]).join('')}
                        </div>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2 mb-0.5">
                            <span className="text-xs font-semibold text-white">{r.name}</span>
                            <span className="text-[10px] text-yellow-400">{'★'.repeat(r.stars)}{'☆'.repeat(5 - r.stars)}</span>
                            <span className="text-[10px] text-gray-500">{r.time}</span>
                          </div>
                          <p className="text-[11px] text-gray-400 truncate">{r.text}</p>
                        </div>
                        <span className={`text-[10px] px-2 py-0.5 rounded-full flex-shrink-0 ${r.replied ? 'bg-emerald-500/10 text-emerald-400' : 'bg-white/[0.05] text-gray-500'}`}>
                          {r.replied ? 'Replied' : 'No reply'}
                        </span>
                      </div>
                    ))}
                  </div>

                  {/* Locked sections */}
                  {[
                    { title: 'Your Impact — Chad only', desc: 'See how Ominvo is saving you time and protecting your revenue.' },
                    { title: 'Performance Analytics — Chad only', desc: 'Rating trends, response rates, and your full performance breakdown.' },
                    { title: 'AI Insights — Chad only', desc: 'Recurring complaints, consistent strengths, and trends to monitor.' },
                  ].map(locked => (
                    <div key={locked.title} className="relative bg-white/[0.03] border border-white/[0.07] rounded-xl h-24 overflow-hidden">
                      <div className="absolute inset-0 bg-black/50 backdrop-blur-[3px] flex flex-col items-center justify-center gap-1.5">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#F5B84B" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                          <rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>
                        </svg>
                        <p className="text-white text-xs font-semibold">{locked.title}</p>
                        <p className="text-gray-400 text-[10px]">{locked.desc}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Noob annotations */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-8">
                {[
                  { label: 'Stats bar', body: 'Always visible. Shows total reviews, last review with star rating, response timer (turns red when a review is unanswered for 48h+), and your average rating with trend.' },
                  { label: 'Review feed', body: 'Lists every review with reviewer name, star rating, review text, timestamp, and whether you have replied. On Noob, capped at 10 reviews per month.' },
                  { label: 'Reply drafts', body: 'Click any review to see the AI-drafted reply. You get 5 draft generations per month on Noob. Edit the text and copy it — posting directly to Google requires a paid plan.' },
                  { label: 'Locked panels', body: 'Your Impact, Performance Analytics, AI Insights, and Competitor Tracking are visible but blurred. They unlock on Chad or GigaChad. You can see exactly what you are missing before upgrading.' },
                ].map(a => (
                  <div key={a.label} className="bg-[#161616] border border-white/[0.08] rounded-xl p-4">
                    <p className="text-white text-xs font-semibold mb-1">{a.label}</p>
                    <p className="text-gray-500 text-xs leading-relaxed">{a.body}</p>
                  </div>
                ))}
              </div>

              <div className="bg-[#161616] border border-white/[0.10] rounded-xl p-5 flex items-start gap-4">
                <div className="w-8 h-8 rounded-full bg-white/[0.05] border border-white/10 flex items-center justify-center flex-shrink-0 mt-0.5">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#9ca3af" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/>
                  </svg>
                </div>
                <div>
                  <p className="text-white text-sm font-semibold mb-1">What Noob cannot do</p>
                  <ul className="text-gray-500 text-xs space-y-1 leading-relaxed">
                    <li>• No email alerts — you find out about reviews when you check the dashboard</li>
                    <li>• 10 reviews/month cap — older reviews roll off</li>
                    <li>• 5 AI drafts/month — drafts only, no direct posting to Google</li>
                    <li>• No analytics, no insights, no competitor tracking</li>
                    <li>• No digest preferences or alert filters</li>
                  </ul>
                  <Link href="/pricing" className="inline-block mt-3 text-xs text-[#F5B84B] hover:opacity-80">
                    See what Chad unlocks →
                  </Link>
                </div>
              </div>
            </section>

            {/* ── SECTION: CHAD ── */}
            <section id="chad">
              <div className="flex items-start justify-between mb-2 flex-wrap gap-3">
                <div>
                  <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-1">Chad</p>
                  <h2 className="font-serif text-3xl text-white">The full product.</h2>
                </div>
                <div className="text-right">
                  <span className="bg-[#F5B84B]/10 border border-[#F5B84B]/30 text-[#F5B84B] text-sm font-semibold px-4 py-1.5 rounded-full">$24/mo annual</span>
                  <p className="text-gray-500 text-xs mt-1">$30/mo monthly · Save $72/yr on annual</p>
                </div>
              </div>
              <p className="text-gray-400 text-sm leading-relaxed mb-8 max-w-2xl">
                Chad unlocks the full dashboard — unlimited reviews, unlimited AI reply drafts, instant email alerts, performance analytics, and AI insights. This is the tier most solo owners need. <Link href="/features/instant-alerts" className="text-[#F5B84B] hover:opacity-80">Instant alerts</Link>, <Link href="/features/ai-replies" className="text-[#F5B84B] hover:opacity-80">AI replies</Link>, and <Link href="/features/analytics-dashboard" className="text-[#F5B84B] hover:opacity-80">full analytics</Link> all included.
              </p>

              {/* CHAD DASHBOARD MOCKUP */}
              <div className="bg-[#111111] border border-white/[0.08] rounded-2xl overflow-hidden mb-6">
                <div className="bg-[#0d0d0d] border-b border-white/[0.06] px-5 py-3 flex items-center gap-2">
                  <div className="w-2.5 h-2.5 rounded-full bg-white/10" />
                  <div className="w-2.5 h-2.5 rounded-full bg-white/10" />
                  <div className="w-2.5 h-2.5 rounded-full bg-white/10" />
                  <span className="ml-3 text-xs text-gray-500 font-mono">ominvo.com/dashboard — Chad plan</span>
                </div>
                <div className="p-5 space-y-4">

                  {/* Stats bar */}
                  <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
                    {[
                      { label: 'Total Reviews', value: '8', sub: '↑ 2 this month', subColor: 'text-emerald-400' },
                      { label: 'Last Review', value: '★★★★★', sub: '2 days ago · Google', subColor: 'text-gray-500' },
                      { label: 'Response Timer', value: '2h 14m left', sub: 'James Kowalski', subColor: 'text-yellow-400', valueColor: 'text-yellow-400 text-sm font-semibold' },
                      { label: 'Average Rating', value: '4.1 ★', sub: '↓ 0.2 this month', subColor: 'text-red-400' },
                    ].map(card => (
                      <div key={card.label} className="bg-white/[0.04] border border-white/[0.08] rounded-xl px-4 py-4">
                        <p className="text-[10px] uppercase tracking-widest text-gray-500 mb-2">{card.label}</p>
                        <p className={`font-bold mb-1 ${card.valueColor ?? 'text-white text-2xl'}`}>{card.value}</p>
                        <p className={`text-[11px] ${card.subColor}`}>{card.sub}</p>
                      </div>
                    ))}
                  </div>

                  {/* Your Impact — unlocked */}
                  <div className="bg-white/[0.03] border border-white/[0.07] rounded-xl p-4">
                    <p className="text-[11px] uppercase tracking-widest text-gray-500 mb-3 pl-3 border-l-2 border-[#F5B84B]/40">Your Impact</p>
                    <div className="grid grid-cols-3 gap-3">
                      {[
                        { label: 'Time Saved', value: '54 min', sub: 'From 3 AI replies posted' },
                        { label: 'Rating Lift', value: '—', sub: 'Building baseline' },
                        { label: 'Revenue Impact', value: '—', sub: 'Estimated · unlocks soon' },
                      ].map(c => (
                        <div key={c.label} className="bg-white/[0.04] border border-white/[0.08] rounded-xl p-3">
                          <p className="text-[10px] uppercase tracking-widest text-gray-500 mb-2">{c.label}</p>
                          <p className="text-xl font-bold text-white mb-1">{c.value}</p>
                          <p className="text-[10px] text-gray-500">{c.sub}</p>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Performance — unlocked */}
                  <div className="bg-white/[0.03] border border-white/[0.07] rounded-xl p-4">
                    <p className="text-[11px] uppercase tracking-widest text-gray-500 mb-3 pl-3 border-l-2 border-[#F5B84B]/40">Performance</p>
                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-3">
                      <div className="lg:col-span-2 bg-white/[0.03] rounded-xl p-3">
                        <p className="text-[10px] text-gray-500 mb-2">Rating Trend — 30 days</p>
                        <svg viewBox="0 0 320 80" className="w-full h-16">
                          <defs>
                            <linearGradient id="gold-grad" x1="0" y1="0" x2="0" y2="1">
                              <stop offset="0%" stopColor="#F5B84B" stopOpacity="0.3"/>
                              <stop offset="100%" stopColor="#F5B84B" stopOpacity="0"/>
                            </linearGradient>
                          </defs>
                          {[20,40,60].map(y => <line key={y} x1="0" y1={y} x2="320" y2={y} stroke="white" strokeOpacity="0.05" strokeWidth="1"/>)}
                          <polyline fill="none" stroke="#F5B84B" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"
                            points="0,55 40,45 80,35 120,40 160,30 200,25 240,20 280,18 320,15"/>
                          <polygon fill="url(#gold-grad)"
                            points="0,55 40,45 80,35 120,40 160,30 200,25 240,20 280,18 320,15 320,80 0,80"/>
                          {([[0,55],[80,35],[160,30],[280,18],[320,15]] as [number,number][]).map(([x,y],i) => (
                            <circle key={i} cx={x} cy={y} r="3" fill="#F5B84B"/>
                          ))}
                        </svg>
                      </div>
                      <div className="bg-white/[0.03] rounded-xl overflow-hidden">
                        {[
                          { k: 'Review Velocity', v: '2 this month' },
                          { k: 'Response Rate', v: '62%' },
                          { k: 'Total Replied', v: '5 of 8' },
                          { k: 'Avg Rating', v: '4.1 ★' },
                        ].map((row, i) => (
                          <div key={row.k} className={`px-3 py-2 flex justify-between items-center ${i > 0 ? 'border-t border-white/[0.05]' : ''}`}>
                            <span className="text-[10px] text-gray-500">{row.k}</span>
                            <span className="text-[10px] text-white font-semibold">{row.v}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>

                  {/* AI Insights — unlocked */}
                  <div className="bg-white/[0.03] border border-white/[0.07] rounded-xl p-4">
                    <p className="text-[11px] uppercase tracking-widest text-gray-500 mb-3 pl-3 border-l-2 border-[#F5B84B]/40">AI Insights</p>
                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                      {[
                        { color: 'border-red-500/40', dot: 'bg-red-500', label: 'Recurring Complaint', text: 'Wait times mentioned in 2 of 3 negative reviews this month.' },
                        { color: 'border-emerald-500/40', dot: 'bg-emerald-500', label: 'Consistent Strength', text: 'Staff friendliness praised in 4 of 5 five-star reviews.' },
                        { color: 'border-[#F5B84B]/40', dot: 'bg-[#F5B84B]', label: 'Trend to Monitor', text: 'Response rate dropped 12% vs last month.' },
                      ].map(ins => (
                        <div key={ins.label} className={`bg-white/[0.03] border ${ins.color} rounded-xl p-3`}>
                          <div className="flex items-center gap-2 mb-2">
                            <div className={`w-2 h-2 rounded-full ${ins.dot}`}/>
                            <p className="text-[10px] text-white font-semibold">{ins.label}</p>
                          </div>
                          <p className="text-[10px] text-gray-400 leading-relaxed">{ins.text}</p>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Competitor tracking — locked for Chad */}
                  <div className="relative bg-white/[0.03] border border-white/[0.07] rounded-xl h-20 overflow-hidden">
                    <div className="absolute inset-0 bg-black/50 backdrop-blur-[3px] flex flex-col items-center justify-center gap-1">
                      <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#9ca3af" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                        <rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>
                      </svg>
                      <p className="text-gray-400 text-xs font-semibold">Competitor Tracking — GigaChad feature</p>
                    </div>
                  </div>
                </div>
              </div>

              {/* Chad annotations */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-8">
                {[
                  { label: 'Unlimited reviews', body: 'No monthly cap. Every review Google sends us lands in your feed, permanently. Scroll back as far as your Google history goes.' },
                  { label: 'Instant email alerts', body: 'The moment a new review arrives, you get an email with the star rating, reviewer name, and excerpt. Configure all reviews or 1–3 star only. See alert preferences →' },
                  { label: 'Your Impact panel', body: 'Tracks time saved from AI replies (18 min avg per manual reply). Rating lift and revenue impact unlock after enough replies are posted to establish a baseline.' },
                  { label: 'Performance analytics', body: 'Rating trend chart (30-day SVG line chart), review velocity, response rate vs industry average (~35%), total replied count, and average rating this month.' },
                  { label: 'AI Insights cards', body: 'Three cards updated with every new review: recurring complaints (red), consistent strengths (green), and trends to monitor (gold). Pattern-matched across your full history.' },
                  { label: 'Alert preferences', body: 'Master toggle, star filter (all vs 1–3 star), and digest frequency (instant / daily at custom time / weekly on custom day). All configurable from Settings.' },
                ].map(a => (
                  <div key={a.label} className="bg-[#161616] border border-white/[0.08] rounded-xl p-4">
                    <p className="text-white text-xs font-semibold mb-1">{a.label}</p>
                    <p className="text-gray-500 text-xs leading-relaxed">{a.body}</p>
                  </div>
                ))}
              </div>

              {/* Chad settings mockup */}
              <h3 className="text-white font-semibold text-base mb-4">Settings on Chad</h3>
              <div className="bg-[#111111] border border-white/[0.08] rounded-2xl overflow-hidden mb-6">
                <div className="bg-[#0d0d0d] border-b border-white/[0.06] px-5 py-3 flex items-center gap-2">
                  <span className="text-xs text-gray-500 font-mono">ominvo.com/settings — Chad plan</span>
                </div>
                <div className="p-5 space-y-3">
                  <div className="bg-white/[0.03] border border-white/[0.07] rounded-xl p-4">
                    <p className="text-white font-semibold text-xs mb-3">Business Info</p>
                    <div className="space-y-2">
                      <div className="bg-white/[0.04] border border-white/[0.08] rounded-lg px-3 py-2 text-xs text-gray-400">Sarah&apos;s Salon</div>
                      <div className="bg-white/[0.04] border border-white/[0.08] rounded-lg px-3 py-2 text-xs text-gray-400">Salon</div>
                      <button className="bg-white text-black text-xs font-semibold rounded-full px-4 py-1.5">Save changes</button>
                    </div>
                  </div>
                  <div className="bg-white/[0.03] border border-white/[0.07] rounded-xl p-4">
                    <p className="text-white font-semibold text-xs mb-3">Notifications</p>
                    <div className="flex items-center justify-between mb-3">
                      <span className="text-xs text-gray-300">Email alerts for new reviews</span>
                      <div className="w-11 h-6 rounded-full bg-[#F5B84B] flex items-center justify-end pr-0.5">
                        <div className="w-5 h-5 rounded-full bg-white shadow"/>
                      </div>
                    </div>
                    <div className="flex gap-2 mb-3">
                      <span className="bg-[#F5B84B] text-black text-[10px] font-semibold px-3 py-1 rounded-full">All reviews</span>
                      <span className="bg-white/[0.06] text-gray-400 text-[10px] px-3 py-1 rounded-full">1–3 ★ only</span>
                    </div>
                    <div className="flex gap-2">
                      <span className="bg-[#F5B84B] text-black text-[10px] font-semibold px-3 py-1 rounded-full">Instant</span>
                      <span className="bg-white/[0.06] text-gray-400 text-[10px] px-3 py-1 rounded-full">Daily</span>
                      <span className="bg-white/[0.06] text-gray-400 text-[10px] px-3 py-1 rounded-full">Weekly</span>
                    </div>
                  </div>
                  <div className="bg-white/[0.03] border border-white/[0.07] rounded-xl p-4">
                    <p className="text-white font-semibold text-xs mb-3">Your Plan</p>
                    <div className="flex items-center gap-2 mb-3">
                      <span className="bg-[#F5B84B]/10 text-[#F5B84B] text-[10px] font-semibold px-2 py-0.5 rounded-full border border-[#F5B84B]/30">Chad</span>
                      <span className="text-gray-500 text-[10px]">Unlimited reviews &amp; AI replies</span>
                    </div>
                    <button className="border border-white/20 text-white text-[10px] rounded-full px-3 py-1.5">Manage billing</button>
                  </div>
                </div>
              </div>

              <div className="bg-[#161616] border border-white/[0.10] rounded-xl p-5 flex items-start gap-4">
                <div className="w-8 h-8 rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/20 flex items-center justify-center flex-shrink-0 mt-0.5">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#F5B84B" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/>
                  </svg>
                </div>
                <div>
                  <p className="text-white text-sm font-semibold mb-1">What Chad cannot do</p>
                  <ul className="text-gray-500 text-xs space-y-1 leading-relaxed">
                    <li>• No competitor tracking — you cannot see how nearby businesses compare</li>
                    <li>• No team accounts — only the owner can log in</li>
                    <li>• No review generation via QR code or SMS</li>
                    <li>• No AI tone learning — replies do not adapt to your voice over time</li>
                    <li>• No monthly report card email</li>
                  </ul>
                  <Link href="/features/smart-filters" className="inline-block mt-3 text-xs text-[#F5B84B] hover:opacity-80">
                    See what GigaChad adds →
                  </Link>
                </div>
              </div>
            </section>

            {/* ── SECTION: GIGACHAD ── */}
            <section id="gigachad">
              <div className="flex items-start justify-between mb-2 flex-wrap gap-3">
                <div>
                  <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] mb-1">GigaChad</p>
                  <h2 className="font-serif text-3xl" style={GRADIENT_HEADING}>The complete stack.</h2>
                </div>
                <div className="text-right">
                  <span className="bg-[#F5B84B] text-black text-sm font-bold px-4 py-1.5 rounded-full">$79/mo annual</span>
                  <p className="text-gray-500 text-xs mt-1">$99/mo monthly · Save $240/yr on annual</p>
                </div>
              </div>
              <p className="text-gray-400 text-sm leading-relaxed mb-8 max-w-2xl">
                GigaChad has everything in Chad plus competitor tracking, team accounts (3 seats), review generation via QR code, AI tone learning, and a monthly report card. If you are running a serious operation or have staff, this is the tier. <Link href="/features/smart-filters" className="text-[#F5B84B] hover:opacity-80">Smart filters</Link> and <Link href="/features/alert-preferences" className="text-[#F5B84B] hover:opacity-80">full alert preferences</Link> included.
              </p>

              {/* GIGACHAD DASHBOARD MOCKUP */}
              <div className="bg-[#111111] border border-[#F5B84B]/20 rounded-2xl overflow-hidden mb-6">
                <div className="bg-[#0d0d0d] border-b border-[#F5B84B]/10 px-5 py-3 flex items-center gap-2">
                  <div className="w-2.5 h-2.5 rounded-full bg-[#F5B84B]/30" />
                  <div className="w-2.5 h-2.5 rounded-full bg-[#F5B84B]/20" />
                  <div className="w-2.5 h-2.5 rounded-full bg-[#F5B84B]/10" />
                  <span className="ml-3 text-xs text-[#F5B84B]/60 font-mono">ominvo.com/dashboard — GigaChad plan</span>
                </div>
                <div className="p-5 space-y-4">

                  <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
                    {[
                      { label: 'Total Reviews', value: '8', sub: '↑ 2 this month', subColor: 'text-emerald-400' },
                      { label: 'Last Review', value: '★★★★★', sub: '2 days ago · Google', subColor: 'text-gray-500' },
                      { label: 'Response Timer', value: 'All caught up', sub: '100% response rate', subColor: 'text-emerald-400', valueColor: 'text-emerald-400 text-xs font-semibold' },
                      { label: 'Average Rating', value: '4.1 ★', sub: '↑ 0.3 this month', subColor: 'text-emerald-400' },
                    ].map(card => (
                      <div key={card.label} className="bg-[#F5B84B]/[0.04] border border-[#F5B84B]/15 rounded-xl px-4 py-4">
                        <p className="text-[10px] uppercase tracking-widest text-gray-500 mb-2">{card.label}</p>
                        <p className={`font-bold mb-1 ${card.valueColor ?? 'text-white text-2xl'}`}>{card.value}</p>
                        <p className={`text-[11px] ${card.subColor}`}>{card.sub}</p>
                      </div>
                    ))}
                  </div>

                  {/* Competitor Tracking — UNLOCKED */}
                  <div className="bg-white/[0.03] border border-[#F5B84B]/20 rounded-xl p-4">
                    <div className="flex items-center justify-between mb-3">
                      <p className="text-[11px] uppercase tracking-widest text-gray-500 pl-3 border-l-2 border-[#F5B84B]/40">Competitor Tracking</p>
                      <span className="text-[10px] bg-[#F5B84B]/10 text-[#F5B84B] px-2 py-0.5 rounded-full">GigaChad</span>
                    </div>
                    <div className="space-y-2">
                      {[
                        { name: 'Your Business', rating: '4.1', reviews: '8', bar: 82, you: true },
                        { name: 'Competitor A', rating: '4.4', reviews: '124', bar: 88, you: false },
                        { name: 'Competitor B', rating: '3.8', reviews: '67', bar: 76, you: false },
                      ].map(c => (
                        <div key={c.name} className="flex items-center gap-3">
                          <span className={`text-[10px] w-28 flex-shrink-0 ${c.you ? 'text-[#F5B84B] font-semibold' : 'text-gray-400'}`}>{c.name}</span>
                          <div className="flex-1 bg-white/[0.04] rounded-full h-1.5 overflow-hidden">
                            <div className={`h-full rounded-full ${c.you ? 'bg-[#F5B84B]' : 'bg-white/20'}`} style={{ width: `${c.bar}%` }} />
                          </div>
                          <span className="text-[10px] text-white w-6 text-right">{c.rating}★</span>
                          <span className="text-[10px] text-gray-500 w-12 text-right">{c.reviews} reviews</span>
                        </div>
                      ))}
                    </div>
                    <p className="text-[10px] text-gray-500 mt-3">Available after Google Business Profile connection is live · July 23, 2026</p>
                  </div>

                  {/* Team section preview */}
                  <div className="bg-white/[0.03] border border-[#F5B84B]/15 rounded-xl p-4">
                    <p className="text-[11px] uppercase tracking-widest text-gray-500 mb-3 pl-3 border-l-2 border-[#F5B84B]/40">Team</p>
                    <div className="space-y-2">
                      {[
                        { name: 'Sarah Mitchell', status: 'Active' },
                        { name: '— invite slot —', status: 'Empty' },
                        { name: '— invite slot —', status: 'Empty' },
                      ].map((m, i) => (
                        <div key={i} className="flex items-center justify-between">
                          <div className="flex items-center gap-2">
                            <div className="w-6 h-6 rounded-full bg-white/10 flex items-center justify-center text-[9px] text-gray-400">
                              {m.status === 'Active' ? 'SM' : '+'}
                            </div>
                            <span className={`text-[10px] ${m.status === 'Active' ? 'text-white' : 'text-gray-600'}`}>{m.name}</span>
                          </div>
                          {m.status === 'Empty'
                            ? <button className="text-[9px] border border-white/15 text-gray-400 rounded-full px-2 py-0.5">Invite</button>
                            : <span className="text-[9px] text-emerald-400">Active</span>
                          }
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </div>

              {/* GigaChad annotations */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-8">
                {[
                  { label: 'Competitor tracking', body: 'See your star rating and review count vs nearby competitors on a horizontal bar chart. Updated automatically when new review data arrives. Available after GBP API goes live July 23.' },
                  { label: 'Team accounts — 3 seats', body: 'Add up to 2 additional team members (3 total including the owner). Each gets their own login with access to the dashboard and AI reply drafts. Managed from Settings → Team.' },
                  { label: 'Review generation', body: 'GigaChad gets a unique QR code and review link to share with customers. Point your phone at the QR, customer lands on your Google review page. Available after GBP API goes live.' },
                  { label: 'AI tone learning', body: 'After enough approved replies, the AI starts matching your vocabulary, sentence length, and signing-off style. Replies feel less generic over time. Passive — no configuration needed.' },
                  { label: 'Monthly report card', body: 'An automated email on the 1st of each month: rating trend, response rate, reply count, AI insights summary, and a comparison to the prior month.' },
                  { label: 'Priority support', body: 'GigaChad subscribers get phone + email support with faster response SLAs. Contact support@ominvo.com with your account email to flag the priority tier.' },
                ].map(a => (
                  <div key={a.label} className="bg-[#161616] border border-[#F5B84B]/10 rounded-xl p-4">
                    <p className="text-white text-xs font-semibold mb-1">{a.label}</p>
                    <p className="text-gray-500 text-xs leading-relaxed">{a.body}</p>
                  </div>
                ))}
              </div>

              <div className="bg-[#0f0d08] border border-[#F5B84B]/30 rounded-xl p-5">
                <p className="text-[#F5B84B] text-sm font-semibold mb-2">Why GigaChad is the best choice</p>
                <p className="text-gray-400 text-xs leading-relaxed mb-3">
                  Chad gives you the full solo-operator experience. GigaChad is for owners who want the competitive edge — knowing where you stand vs nearby businesses, generating more reviews proactively, and having your team work from the same dashboard. The $240/year saving on annual makes the per-month cost $79. For a single location that gets even one extra customer per month from a better reputation, it pays for itself.
                </p>
                <Link href="/roi-calculator" className="text-xs text-[#F5B84B] hover:opacity-80">
                  Calculate your ROI →
                </Link>
              </div>
            </section>

            {/* ── SECTION: COMPARE PLANS ── */}
            <section id="compare">
              <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-2">Compare</p>
              <h2 className="font-serif text-3xl mb-4" style={GRADIENT_HEADING}>All plans, side by side.</h2>
              <p className="text-gray-400 text-sm mb-8">Annual pricing shown. <Link href="/pricing" className="text-[#F5B84B] hover:opacity-80">See full pricing page →</Link></p>

              <div className="overflow-x-auto">
                <table className="w-full text-sm border-collapse">
                  <thead>
                    <tr>
                      <th className="text-left py-3 px-4 text-gray-500 text-xs font-semibold w-1/2">Feature</th>
                      <th className="text-center py-3 px-4 text-gray-400 text-xs font-semibold">Noob<br/><span className="text-gray-600 font-normal">Free</span></th>
                      <th className="text-center py-3 px-4 text-[#F5B84B] text-xs font-semibold">Chad<br/><span className="text-gray-400 font-normal">$24/mo</span></th>
                      <th className="text-center py-3 px-4 text-[#F5B84B] text-xs font-bold">GigaChad<br/><span className="font-normal">$79/mo</span></th>
                    </tr>
                    <tr>
                      <td colSpan={4} className="pb-2">
                        <div className="w-full h-px bg-white/[0.08]"/>
                      </td>
                    </tr>
                  </thead>
                  <tbody>
                    {[
                      { category: 'Reviews & Replies', rows: [
                        { feature: 'Reviews per month', noob: '10', chad: 'Unlimited', gigachad: 'Unlimited' },
                        { feature: 'AI reply drafts', noob: '5/mo', chad: 'Unlimited', gigachad: 'Unlimited' },
                        { feature: 'Direct reply posting to Google', noob: '✗', chad: '✓', gigachad: '✓' },
                        { feature: 'Review generation (QR + link)', noob: '✗', chad: '✗', gigachad: '✓' },
                        { feature: 'AI tone learning', noob: '✗', chad: '✗', gigachad: '✓' },
                      ]},
                      { category: 'Alerts & Notifications', rows: [
                        { feature: 'Email alerts', noob: '✗', chad: '✓', gigachad: '✓' },
                        { feature: 'Star rating filter (all vs 1–3★)', noob: '✗', chad: '✓', gigachad: '✓' },
                        { feature: 'Digest frequency (instant/daily/weekly)', noob: '✗', chad: '✓', gigachad: '✓' },
                        { feature: 'Time-of-day delivery picker', noob: '✗', chad: '✓', gigachad: '✓' },
                      ]},
                      { category: 'Analytics & Insights', rows: [
                        { feature: 'Stats bar (total reviews, avg rating)', noob: '✓', chad: '✓', gigachad: '✓' },
                        { feature: 'Your Impact panel (time saved)', noob: '✗', chad: '✓', gigachad: '✓' },
                        { feature: 'Rating trend chart', noob: '✗', chad: '✓', gigachad: '✓' },
                        { feature: 'Response rate analytics', noob: '✗', chad: '✓', gigachad: '✓' },
                        { feature: 'AI Insights (3 cards)', noob: '✗', chad: '✓', gigachad: '✓' },
                        { feature: 'Competitor tracking', noob: '✗', chad: '✗', gigachad: '✓' },
                        { feature: 'Monthly report card email', noob: '✗', chad: '✗', gigachad: '✓' },
                      ]},
                      { category: 'Team & Support', rows: [
                        { feature: 'Team accounts', noob: '✗', chad: '✗', gigachad: '3 seats' },
                        { feature: 'Support', noob: 'Email', chad: 'Priority email', gigachad: 'Phone + email' },
                      ]},
                      { category: 'Platforms', rows: [
                        { feature: 'Google Business Profile', noob: 'Beta', chad: 'Beta', gigachad: 'Beta' },
                        { feature: 'More platforms', noob: 'Coming soon', chad: 'Coming soon', gigachad: 'Coming soon' },
                      ]},
                    ].map(group => (
                      <React.Fragment key={group.category}>
                        <tr>
                          <td colSpan={4} className="pt-6 pb-2 px-4">
                            <span className="text-[10px] uppercase tracking-widest text-gray-500 font-semibold">{group.category}</span>
                          </td>
                        </tr>
                        {group.rows.map((row, i) => (
                          <tr key={row.feature} className={i % 2 === 0 ? 'bg-white/[0.02]' : ''}>
                            <td className="py-2.5 px-4 text-gray-300 text-xs">{row.feature}</td>
                            <td className="py-2.5 px-4 text-center text-xs text-gray-400">{row.noob}</td>
                            <td className="py-2.5 px-4 text-center text-xs text-[#F5B84B]/80">{row.chad}</td>
                            <td className="py-2.5 px-4 text-center text-xs font-semibold text-[#F5B84B]">{row.gigachad}</td>
                          </tr>
                        ))}
                      </React.Fragment>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>

            {/* ── SECTION: PLATFORMS ── */}
            <section id="platforms">
              <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-2">Platforms</p>
              <h2 className="font-serif text-3xl mb-4" style={GRADIENT_HEADING}>Google first. More coming.</h2>
              <p className="text-gray-400 text-sm leading-relaxed mb-8 max-w-2xl">
                Ominvo currently connects to Google Business Profile — the platform that drives the most review-based decisions for small US businesses. Additional platforms are on the roadmap. We will announce them as they go live.
              </p>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 max-w-2xl">
                <div className="bg-[#161616] border border-[#F5B84B]/25 rounded-2xl p-5">
                  <span className="inline-flex bg-[#F5B84B]/10 text-[#F5B84B] text-xs px-2 py-0.5 rounded-full mb-3">Live in beta</span>
                  <p className="text-white font-semibold text-sm mb-1">Google Business Profile</p>
                  <p className="text-gray-400 text-xs leading-relaxed">Alerts, AI replies, analytics, and competitor tracking — all connected via the official Business Profile API.</p>
                </div>
                <div className="bg-[#161616] border border-white/[0.08] rounded-2xl p-5">
                  <span className="inline-flex bg-white/[0.06] text-gray-400 text-xs px-2 py-0.5 rounded-full mb-3">Coming soon</span>
                  <p className="text-white/50 font-semibold text-sm mb-1">More platforms</p>
                  <p className="text-gray-500 text-xs leading-relaxed">Additional review platforms are on the roadmap. We will announce them as they go live.</p>
                </div>
              </div>
            </section>

            {/* ── SECTION: GET STARTED ── */}
            <section id="get-started" className="pb-10">
              <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-2">Get started</p>
              <h2 className="font-serif text-3xl mb-4" style={GRADIENT_HEADING}>Ready to see it for yourself?</h2>
              <p className="text-gray-400 text-sm leading-relaxed mb-8 max-w-2xl">
                Ominvo launches July 23, 2026. Join the waitlist to get early access. The Noob plan is free forever — no card needed. Paid plans start at $24/mo on annual billing.
              </p>
              <div className="flex flex-wrap gap-3 mb-6">
                <Link href="/waitlist" className="inline-block bg-[#F5B84B] text-black rounded-full px-6 py-3 text-sm font-bold hover:bg-[#e5a93b] transition-colors">
                  Join the waitlist
                </Link>
                <Link href="/pricing" className="inline-block border border-white/20 text-white rounded-full px-6 py-3 text-sm font-medium hover:bg-white/5 transition-colors">
                  See pricing
                </Link>
                <Link href="/roi-calculator" className="inline-block border border-white/20 text-white rounded-full px-6 py-3 text-sm font-medium hover:bg-white/5 transition-colors">
                  ROI Calculator
                </Link>
              </div>
              <p className="text-gray-600 text-xs">
                No credit card required for Noob. Cancel paid plans anytime. Questions?{' '}
                <a href="mailto:support@ominvo.com" className="text-gray-400 hover:text-white transition-colors">support@ominvo.com</a>
              </p>
            </section>

          </main>
        </div>
      </div>

      <SiteFooter />
    </div>
  )
}
