import type { Metadata } from 'next'
import Link from 'next/link'
import { Search, Zap, MessageSquare, BarChart2, Bell, Settings, Users, Star, CheckCircle, Lock } from 'lucide-react'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import SunEffect from '@/components/home/SunEffect'

export const metadata: Metadata = {
  title: 'How It Works — Ominvo',
  description: 'Everything Ominvo does, how it works, and what you get on each plan. From Google review alerts to AI-drafted replies — here is the full picture before you sign up.',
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

export default function HowItWorksPage() {
  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      {/* HERO */}
      <section className="relative px-4 sm:px-6 md:px-12 pt-20 sm:pt-28 pb-16 sm:pb-20 overflow-hidden">
        <SunEffect />
        <div className="relative z-10 max-w-4xl mx-auto text-center">
          <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] font-medium mb-4">
            How It Works
          </p>
          <h1
            className="font-serif text-4xl sm:text-5xl md:text-6xl leading-tight mb-6"
            style={GRADIENT_HEADING}
          >
            Everything Ominvo does. Nothing hidden.
          </h1>
          <p className="text-gray-400 text-base sm:text-lg max-w-2xl mx-auto leading-relaxed">
            This page walks you through the full product — how reviews come in, what the dashboard shows, what you can configure, and what each plan actually includes. No sales pitch. Just the product.
          </p>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 2: 3 STEPS */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">
              The flow
            </p>
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              From review to reply in three steps.
            </h2>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            {[
              {
                num: '1',
                title: 'Connect your Google Business Profile',
                body: 'Ominvo links to your Google Business Profile via the official API. Once connected, every new review flows into your dashboard automatically. Currently Google only — more platforms coming soon.',
              },
              {
                num: '2',
                title: 'Reviews land in your dashboard',
                body: 'New reviews appear in real time. You get an email alert the moment one arrives (on Chad and GigaChad). Filter by star rating, read the full text, and see your rating trend over time.',
              },
              {
                num: '3',
                title: 'Reply with AI — or write your own',
                body: 'Ominvo drafts a reply for every review using AI. Edit it, approve it, or ignore it. The AI learns your tone over time on GigaChad. Replies post directly to Google once the API is live.',
              },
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

      {/* SECTION 3: THE DASHBOARD */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-4">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">
              The dashboard
            </p>
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              What you see when you log in.
            </h2>
          </div>
          <p className="text-gray-400 text-sm max-w-3xl mx-auto text-center mb-10">
            The dashboard is where everything comes together. Here is every section, what it shows, and which plan unlocks it.
          </p>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
            {/* Review feed */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
              <div className="flex items-start justify-between mb-3">
                <Search className="w-5 h-5 text-[#F5B84B] flex-shrink-0 mt-0.5" />
                <span className="bg-white/[0.06] text-gray-400 text-xs px-2 py-0.5 rounded-full">All plans</span>
              </div>
              <p className="text-white font-semibold text-base mb-2">Review feed</p>
              <p className="text-gray-500 text-sm leading-relaxed">
                Every Google review your business has received, in one place. See the star rating, reviewer name, review text, and whether you've replied. Noob gets up to 10 reviews per month.
              </p>
            </div>

            {/* Instant alerts */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
              <div className="flex items-start justify-between mb-3">
                <Bell className="w-5 h-5 text-[#F5B84B] flex-shrink-0 mt-0.5" />
                <span className="bg-[#F5B84B]/10 text-[#F5B84B] text-xs px-2 py-0.5 rounded-full">Chad + GigaChad</span>
              </div>
              <p className="text-white font-semibold text-base mb-2">
                <Link href="/features/instant-alerts" className="text-[#F5B84B] hover:opacity-80 transition-opacity">
                  Instant alerts
                </Link>
              </p>
              <p className="text-gray-500 text-sm leading-relaxed">
                Email alerts land within seconds of a new review arriving. Choose all reviews or 1–3 star only. Set your delivery to instant, daily digest, or weekly digest — with full time-of-day and day-of-week control.
              </p>
            </div>

            {/* AI replies */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
              <div className="flex items-start justify-between mb-3">
                <MessageSquare className="w-5 h-5 text-[#F5B84B] flex-shrink-0 mt-0.5" />
                <span className="bg-[#F5B84B]/10 text-[#F5B84B] text-xs px-2 py-0.5 rounded-full">Chad + GigaChad</span>
              </div>
              <p className="text-white font-semibold text-base mb-2">
                <Link href="/features/ai-replies" className="text-[#F5B84B] hover:opacity-80 transition-opacity">
                  AI replies
                </Link>
              </p>
              <p className="text-gray-500 text-sm leading-relaxed">
                Every review gets an AI-drafted reply you can edit, approve, or discard. Replies match your business name and review context. On GigaChad, the AI learns your tone over repeated use.
              </p>
            </div>

            {/* Performance analytics */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
              <div className="flex items-start justify-between mb-3">
                <BarChart2 className="w-5 h-5 text-[#F5B84B] flex-shrink-0 mt-0.5" />
                <span className="bg-[#F5B84B]/10 text-[#F5B84B] text-xs px-2 py-0.5 rounded-full">Chad + GigaChad</span>
              </div>
              <p className="text-white font-semibold text-base mb-2">
                <Link href="/features/analytics-dashboard" className="text-[#F5B84B] hover:opacity-80 transition-opacity">
                  Performance analytics
                </Link>
              </p>
              <p className="text-gray-500 text-sm leading-relaxed">
                Rating trend over time, response rate, review volume by month, and ROI from posted replies. See how your reputation is moving, not just where it stands.
              </p>
            </div>

            {/* AI insights */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
              <div className="flex items-start justify-between mb-3">
                <Star className="w-5 h-5 text-[#F5B84B] flex-shrink-0 mt-0.5" />
                <span className="bg-[#F5B84B]/10 text-[#F5B84B] text-xs px-2 py-0.5 rounded-full">Chad + GigaChad</span>
              </div>
              <p className="text-white font-semibold text-base mb-2">AI insights</p>
              <p className="text-gray-500 text-sm leading-relaxed">
                Three live insight cards updated with each new review: recurring complaints, consistent strengths, and trends to monitor. Pattern recognition across your full review history.
              </p>
            </div>

            {/* Competitor tracking */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
              <div className="flex items-start justify-between mb-3">
                <Users className="w-5 h-5 text-[#F5B84B] flex-shrink-0 mt-0.5" />
                <span className="bg-[#F5B84B]/20 text-[#F5B84B] text-xs font-semibold px-2 py-0.5 rounded-full border border-[#F5B84B]/30">GigaChad only</span>
              </div>
              <p className="text-white font-semibold text-base mb-2">Competitor tracking</p>
              <p className="text-gray-500 text-sm leading-relaxed">
                See how your star rating and review count compares to nearby competitors. Updated automatically. Available on GigaChad only.
              </p>
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 4: SETTINGS */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-4">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">
              What you can configure
            </p>
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              Your settings, explained.
            </h2>
          </div>
          <p className="text-gray-400 text-sm max-w-3xl mx-auto text-center mb-10">
            Everything in your account that you can change. Find these under Settings after you log in.
          </p>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
            {/* Business info */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
              <div className="flex items-start justify-between mb-3">
                <Settings className="w-5 h-5 text-[#F5B84B] flex-shrink-0 mt-0.5" />
                <span className="bg-white/[0.06] text-gray-400 text-xs px-2 py-0.5 rounded-full">All plans</span>
              </div>
              <p className="text-white font-semibold text-base mb-2">Business info</p>
              <p className="text-gray-500 text-sm leading-relaxed">
                Your business name and type. Used to personalise AI replies and your dashboard display. Takes 30 seconds to set up.
              </p>
            </div>

            {/* Notifications */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
              <div className="flex items-start justify-between mb-3">
                <Bell className="w-5 h-5 text-[#F5B84B] flex-shrink-0 mt-0.5" />
                <span className="bg-white/[0.06] text-gray-400 text-xs px-2 py-0.5 rounded-full">All plans / Chad + GigaChad</span>
              </div>
              <p className="text-white font-semibold text-base mb-2">Notifications</p>
              <p className="text-gray-500 text-sm leading-relaxed">
                Master toggle for email alerts. When on: choose all reviews or bad reviews only (1–3 stars). On Chad and GigaChad, choose instant delivery or a daily/weekly digest at the exact time you want.{' '}
                <Link href="/features/alert-preferences" className="text-[#F5B84B] hover:opacity-80 transition-opacity">
                  See alert preferences →
                </Link>
              </p>
            </div>

            {/* Your plan */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
              <div className="flex items-start justify-between mb-3">
                <Star className="w-5 h-5 text-[#F5B84B] flex-shrink-0 mt-0.5" />
                <span className="bg-white/[0.06] text-gray-400 text-xs px-2 py-0.5 rounded-full">All plans</span>
              </div>
              <p className="text-white font-semibold text-base mb-2">Your plan</p>
              <p className="text-gray-500 text-sm leading-relaxed">
                See your current tier, upgrade to Chad or GigaChad, or manage your billing.{' '}
                <Link href="/pricing" className="text-[#F5B84B] hover:opacity-80 transition-opacity">
                  Annual plans
                </Link>{' '}
                save 20% — Chad saves $72/year, GigaChad saves $240/year.
              </p>
            </div>

            {/* Team accounts */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
              <div className="flex items-start justify-between mb-3">
                <Users className="w-5 h-5 text-[#F5B84B] flex-shrink-0 mt-0.5" />
                <span className="bg-[#F5B84B]/20 text-[#F5B84B] text-xs font-semibold px-2 py-0.5 rounded-full border border-[#F5B84B]/30">GigaChad only</span>
              </div>
              <p className="text-white font-semibold text-base mb-2">Team accounts</p>
              <p className="text-gray-500 text-sm leading-relaxed">
                Add up to 3 team members who can view the dashboard and draft replies. Each gets their own login. Coming after GBP API goes live.
              </p>
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 5: PLATFORM COVERAGE */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-4">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">
              Where your reviews come from
            </p>
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              Google first. More coming.
            </h2>
          </div>
          <p className="text-gray-400 text-base max-w-2xl mx-auto text-center mb-10">
            Ominvo currently connects to Google Business Profile — the platform that drives the most review-based decisions for small businesses in the US. Additional platforms are on the roadmap. We will add them as integrations are ready.
          </p>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-5 max-w-3xl mx-auto">
            <div className="bg-[#161616] border border-[#F5B84B]/25 rounded-2xl p-6">
              <span className="inline-flex items-center bg-[#F5B84B]/10 text-[#F5B84B] text-xs px-2 py-0.5 rounded-full mb-4">
                Live in beta
              </span>
              <p className="text-white font-semibold text-base mb-2">Google Business Profile</p>
              <p className="text-gray-400 text-sm leading-relaxed">
                Alerts, AI replies, analytics, and competitor tracking — all connected to your Google reviews via the official Business Profile API.
              </p>
            </div>

            <div className="bg-[#161616] border border-white/[0.08] rounded-2xl p-6">
              <span className="inline-flex items-center bg-white/[0.06] text-gray-400 text-xs px-2 py-0.5 rounded-full mb-4">
                Coming soon
              </span>
              <p className="text-white/50 font-semibold text-base mb-2">More platforms</p>
              <p className="text-gray-500 text-sm leading-relaxed">
                Additional review platforms are on the roadmap. We will announce them as they go live.
              </p>
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 6: PLANS COMPARISON */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-4">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">
              Plans
            </p>
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              Three tiers. Pick the one that fits.
            </h2>
          </div>
          <p className="text-gray-400 text-sm text-center mb-12">
            All plans include the core dashboard. Paid plans unlock alerts, AI replies, and analytics. GigaChad adds team accounts, competitor tracking, and review generation.
          </p>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 items-start">

            {/* NOOB */}
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-7 flex flex-col">
              <p className="font-serif text-2xl text-white mb-4">Noob</p>
              <div className="mb-4">
                <span className="text-3xl font-bold text-white">Free</span>
                <span className="text-gray-500 text-sm ml-2">forever</span>
              </div>
              <div className="border-t border-white/10 mb-6" />
              <ul className="space-y-3 mb-8 flex-1">
                {[
                  'Monitor up to 10 reviews/month',
                  '5 AI reply drafts/month',
                  'Google reviews (beta)',
                  'Basic dashboard',
                  'Review feed with star ratings',
                  'Reviewer name and text visible',
                  'Email support',
                  'No credit card required',
                  'Cancel or upgrade anytime',
                  'Free forever — no hidden fees',
                ].map(f => (
                  <li key={f} className="flex items-start gap-2">
                    <CheckCircle className="w-4 h-4 text-gray-500 flex-shrink-0 mt-0.5" />
                    <span className="text-gray-400 text-sm leading-relaxed">{f}</span>
                  </li>
                ))}
              </ul>
              <Link
                href="/waitlist"
                className="block w-full text-center border border-white/20 text-white rounded-full px-6 py-3 text-sm font-medium hover:bg-white/5 transition-colors"
              >
                Join the waitlist
              </Link>
            </div>

            {/* CHAD */}
            <div className="bg-[#161616] border border-white/[0.20] rounded-2xl p-7 flex flex-col">
              <p className="font-serif text-2xl text-white mb-4">Chad</p>
              <div className="mb-4">
                <div className="flex items-baseline gap-2 mb-1">
                  <span className="text-gray-500 text-sm line-through">$30/mo</span>
                </div>
                <span className="text-3xl font-bold text-white">$24</span>
                <span className="text-gray-500 text-sm ml-1">/mo</span>
                <p className="text-gray-500 text-xs mt-1">billed $288/yr</p>
                <span className="inline-flex items-center bg-[#F5B84B]/10 text-[#F5B84B] text-xs px-2 py-0.5 rounded-full mt-2">
                  Save $72/year with annual
                </span>
              </div>
              <div className="border-t border-white/10 mb-6" />
              <ul className="space-y-3 mb-8 flex-1">
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-[#F5B84B]/60 flex-shrink-0 mt-0.5" />
                  <span className="text-gray-300 text-sm leading-relaxed">Unlimited reviews</span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-[#F5B84B]/60 flex-shrink-0 mt-0.5" />
                  <span className="text-gray-300 text-sm leading-relaxed">Unlimited AI reply drafts</span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-[#F5B84B]/60 flex-shrink-0 mt-0.5" />
                  <span className="text-gray-300 text-sm leading-relaxed">Google reviews (beta)</span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-[#F5B84B]/60 flex-shrink-0 mt-0.5" />
                  <span className="text-gray-300 text-sm leading-relaxed">Instant email alerts</span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-[#F5B84B]/60 flex-shrink-0 mt-0.5" />
                  <span className="text-gray-300 text-sm leading-relaxed">
                    <Link href="/features/alert-preferences" className="text-[#F5B84B] hover:opacity-80 transition-opacity">Alert preferences</Link>
                    {' '}— filter + digest control
                  </span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-[#F5B84B]/60 flex-shrink-0 mt-0.5" />
                  <span className="text-gray-300 text-sm leading-relaxed">
                    <Link href="/features/analytics-dashboard" className="text-[#F5B84B] hover:opacity-80 transition-opacity">Full analytics dashboard</Link>
                  </span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-[#F5B84B]/60 flex-shrink-0 mt-0.5" />
                  <span className="text-gray-300 text-sm leading-relaxed">
                    <Link href="/features/ai-replies" className="text-[#F5B84B] hover:opacity-80 transition-opacity">AI replies in your tone</Link>
                  </span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-[#F5B84B]/60 flex-shrink-0 mt-0.5" />
                  <span className="text-gray-300 text-sm leading-relaxed">Rating trend and ROI tracking</span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-[#F5B84B]/60 flex-shrink-0 mt-0.5" />
                  <span className="text-gray-300 text-sm leading-relaxed">Response rate analytics</span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-[#F5B84B]/60 flex-shrink-0 mt-0.5" />
                  <span className="text-gray-300 text-sm leading-relaxed">Priority email support</span>
                </li>
              </ul>
              <Link
                href="/waitlist"
                className="block w-full text-center bg-white/[0.08] text-white rounded-full px-6 py-3 text-sm font-bold hover:bg-white/[0.12] transition-colors"
              >
                Join the waitlist
              </Link>
            </div>

            {/* GIGACHAD */}
            <div className="bg-[#0f0d08] border-2 border-[#F5B84B]/60 rounded-2xl p-7 relative flex flex-col">
              <span className="absolute -top-3 left-1/2 -translate-x-1/2 bg-[#F5B84B] text-black text-xs font-bold px-3 py-1 rounded-full whitespace-nowrap">
                Most powerful
              </span>
              <p className="font-serif text-2xl mb-4" style={GRADIENT_HEADING}>GigaChad</p>
              <div className="mb-4">
                <div className="flex items-baseline gap-2 mb-1">
                  <span className="text-gray-500 text-sm line-through">$99/mo</span>
                </div>
                <span className="text-3xl font-bold text-white">$79</span>
                <span className="text-gray-500 text-sm ml-1">/mo</span>
                <p className="text-gray-500 text-xs mt-1">billed $948/yr</p>
                <span className="inline-flex items-center bg-[#F5B84B]/10 text-[#F5B84B] text-xs px-2 py-0.5 rounded-full mt-2">
                  Save $240/year with annual
                </span>
              </div>
              <div className="border-t border-[#F5B84B]/20 mb-6" />
              <ul className="space-y-3 mb-8 flex-1">
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-[#F5B84B] flex-shrink-0 mt-0.5" />
                  <span className="text-white text-sm leading-relaxed">Everything in Chad</span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-[#F5B84B] flex-shrink-0 mt-0.5" />
                  <span className="text-white text-sm leading-relaxed">Review generation via QR code</span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-[#F5B84B] flex-shrink-0 mt-0.5" />
                  <span className="text-white text-sm leading-relaxed">One-tap reply approval (mobile)</span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-[#F5B84B] flex-shrink-0 mt-0.5" />
                  <span className="text-white text-sm leading-relaxed">Competitor tracking</span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-[#F5B84B] flex-shrink-0 mt-0.5" />
                  <span className="text-white text-sm leading-relaxed">Team accounts — 3 seats</span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-[#F5B84B] flex-shrink-0 mt-0.5" />
                  <span className="text-white text-sm leading-relaxed">Monthly report card email</span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-[#F5B84B] flex-shrink-0 mt-0.5" />
                  <span className="text-white text-sm leading-relaxed">AI tone learning over time</span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-[#F5B84B] flex-shrink-0 mt-0.5" />
                  <span className="text-white text-sm leading-relaxed">
                    <Link href="/features/smart-filters" className="text-[#F5B84B] hover:opacity-80 transition-opacity">Smart filters and reply queue</Link>
                  </span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-[#F5B84B] flex-shrink-0 mt-0.5" />
                  <span className="text-white text-sm leading-relaxed">Priority phone + email support</span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-[#F5B84B] flex-shrink-0 mt-0.5" />
                  <span className="text-white text-sm leading-relaxed">Early access to new features</span>
                </li>
              </ul>
              <Link
                href="/waitlist"
                className="block w-full text-center bg-[#F5B84B] text-black rounded-full px-6 py-3 text-sm font-bold hover:bg-[#e5a93b] transition-colors"
              >
                Join the waitlist
              </Link>
            </div>
          </div>

          <p className="text-gray-500 text-xs text-center mt-6">
            Annual billing saves 20% on all paid plans. Switch anytime from your settings.{' '}
            <Link href="/pricing" className="text-[#F5B84B] hover:opacity-80 transition-opacity">
              See full feature breakdown →
            </Link>
          </p>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* SECTION 7: FINAL CTA */}
      <section className="px-4 sm:px-6 md:px-12 py-20 sm:py-28">
        <div className="max-w-3xl mx-auto text-center">
          <h2
            className="font-serif text-3xl sm:text-4xl md:text-5xl mb-5"
            style={GRADIENT_HEADING}
          >
            Ready to see it for yourself?
          </h2>
          <p className="text-gray-400 text-base sm:text-lg mb-10">
            Join the waitlist. Ominvo launches July 23, 2026. Early access spots are limited.
          </p>
          <div className="flex flex-col sm:flex-row gap-3 justify-center">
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
          <Link
            href="/roi-calculator"
            className="text-[#F5B84B] text-sm underline-offset-2 hover:underline mt-4 block text-center"
          >
            Calculate your ROI first →
          </Link>
        </div>
      </section>

      <SiteFooter />
    </div>
  )
}
