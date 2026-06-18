import type { Metadata } from 'next'
import Link from 'next/link'
import { BarChart3, TrendingUp, Building2, Bell, Crown, Zap } from 'lucide-react'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import SunEffect from '@/components/home/SunEffect'

export const metadata: Metadata = {
  title: 'Competitor Tracking — Ominvo',
  description: 'See your Google rating and review velocity side by side with up to 5 named local competitors. Know if you\'re actually losing ground — not just feeling like you are. GigaChad only.',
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

const FEATURE_TILES = [
  { Icon: BarChart3,  title: 'Rating snapshot',          body: 'Your star average and theirs, side by side. No tab-switching between Google Maps listings, no mental arithmetic.' },
  { Icon: TrendingUp, title: 'Review velocity',           body: 'Who\'s accumulating reviews faster? A competitor gaining 10 reviews a week while you\'re getting 2 is a warning sign — before the ratings gap appears.' },
  { Icon: Building2,  title: 'Track up to 5 competitors', body: 'Enter competitor business names once during setup. Ominvo locates their Google Business Profile and keeps the comparison current.' },
  { Icon: Bell,       title: 'Gap alerts',                body: 'Get notified when a tracked competitor\'s rating climbs above yours or they jump ahead on review count. No manual checking required.' },
  { Icon: Crown,      title: 'GigaChad only',             body: 'Pulling and processing external review data for multiple businesses requires more infrastructure per account. Included on GigaChad ($79/mo annually).' },
  { Icon: Zap,        title: 'No ongoing work',           body: 'After the initial setup, Ominvo handles the rest. Every time new reviews land, your comparison updates automatically.' },
]

export default function CompetitorTrackingPage() {
  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      {/* HERO */}
      <section className="relative px-4 sm:px-6 md:px-12 pt-20 sm:pt-28 pb-16 sm:pb-20 overflow-hidden">
        <SunEffect />
        <div className="relative z-10 max-w-4xl mx-auto text-center">
          <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] font-medium mb-4">
            Competitor Tracking
          </p>
          <h1
            className="font-serif text-4xl sm:text-5xl md:text-6xl leading-tight mb-6"
            style={GRADIENT_HEADING}
          >
            Know where you stand.
          </h1>
          <p className="text-gray-400 text-base sm:text-lg max-w-2xl mx-auto mb-8 leading-relaxed">
            Most owners check competitor ratings by pulling up Google Maps every few weeks. You note their star count, compare it to yours, and move on — without knowing whether the gap is closing or holding. Competitor Tracking changes that. Once our Google Business Profile API connection goes live (estimated July 23), you&apos;ll see your rating and review velocity side by side with up to 5 named local competitors. Not a fuzzy industry benchmark — your actual neighbors, competing for the same customers on the same street.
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
              GigaChad only · Going live ~July 23
            </span>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* HOW IT WORKS */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">
              How it works
            </p>
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              Set up once. Know forever.
            </h2>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            {[
              {
                num: '1',
                title: 'Add your competitors',
                body: 'Enter 1–5 competitor business names in Settings. Ominvo finds their Google Business Profile and confirms the match before saving.',
              },
              {
                num: '2',
                title: 'We pull the data',
                body: 'Once the GBP API goes live (~July 23), Ominvo fetches competitor review counts, star ratings, and velocity automatically. No spreadsheets, no manual lookups.',
              },
              {
                num: '3',
                title: 'See the gap',
                body: 'Your dashboard shows a side-by-side comparison. If a competitor\'s rating climbs past yours or their velocity spikes, you get an alert.',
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

      {/* COMPARISON MOCKUP */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-3xl mx-auto">
          <div className="text-center mb-10">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">
              What you&apos;ll see
            </p>
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              Your neighborhood, ranked.
            </h2>
          </div>

          <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6 sm:p-8">
            <div className="flex items-center justify-between mb-6">
              <p className="text-xs uppercase tracking-[0.16em] text-gray-500 font-semibold">Rating comparison</p>
              <span className="text-[10px] font-semibold tracking-wide text-gray-600 bg-white/[0.04] border border-white/[0.08] px-2 py-0.5 rounded-full">
                Example · Illustrative data
              </span>
            </div>

            <div className="space-y-3">
              {[
                { name: 'Your Business',      rating: 4.7, reviews: 203, weekly: '+8',  you: true  },
                { name: 'Main St Barbershop', rating: 4.9, reviews: 341, weekly: '+13', you: false },
                { name: 'The Cutting Room',   rating: 4.3, reviews: 88,  weekly: '+2',  you: false },
                { name: 'Style & Co.',         rating: 4.6, reviews: 155, weekly: '+5',  you: false },
              ].map(row => (
                <div
                  key={row.name}
                  className={`flex items-center justify-between rounded-xl px-4 py-3 ${
                    row.you
                      ? 'bg-[#F5B84B]/10 border border-[#F5B84B]/20'
                      : 'bg-[#0F0F0F] border border-white/[0.06]'
                  }`}
                >
                  <div className="flex items-center gap-3 min-w-0">
                    <div className={`w-2 h-2 rounded-full flex-shrink-0 ${row.you ? 'bg-[#F5B84B]' : 'bg-gray-600'}`} />
                    <p className={`text-sm font-medium truncate ${row.you ? 'text-white' : 'text-gray-400'}`}>
                      {row.name}
                    </p>
                    {row.you && (
                      <span className="flex-shrink-0 text-[9px] font-bold tracking-wide text-[#F5B84B] bg-[#F5B84B]/10 border border-[#F5B84B]/20 px-1.5 py-0.5 rounded-full">
                        YOU
                      </span>
                    )}
                  </div>
                  <div className="flex items-center gap-5 flex-shrink-0">
                    <p className={`hidden sm:block text-xs ${row.you ? 'text-[#F5B84B]' : 'text-gray-500'}`}>
                      ★ {row.rating.toFixed(1)}
                    </p>
                    <p className={`hidden sm:block text-xs ${row.you ? 'text-gray-300' : 'text-gray-600'}`}>
                      {row.reviews} reviews
                    </p>
                    <p className={`text-xs font-semibold ${row.you ? 'text-[#F5B84B]' : 'text-gray-500'}`}>
                      {row.weekly}/wk
                    </p>
                  </div>
                </div>
              ))}
            </div>

            <p className="text-[11px] text-gray-600 mt-5 text-center">
              Business names, ratings, and review counts above are illustrative. Live data requires GBP API access (~July 23).
            </p>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* FEATURE DETAILS */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-10">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">
              What you get
            </p>
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              Every piece of the picture.
            </h2>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
            {FEATURE_TILES.map(({ Icon, title, body }) => (
              <div key={title} className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
                <Icon size={24} className="text-[#F5B84B] mb-4" />
                <p className="text-white font-semibold text-sm mb-1.5">{title}</p>
                <p className="text-gray-500 text-sm leading-relaxed">{body}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* TIER CALLOUT */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-3xl mx-auto">
          <div className="bg-[#161616] border border-[#F5B84B]/25 rounded-2xl p-8 sm:p-10">
            <h2 className="font-serif text-2xl sm:text-3xl text-white mb-4">
              GigaChad only.
            </h2>
            <p className="text-gray-400 text-sm leading-relaxed mb-6">
              Noob and Chad include everything most single-location businesses need to track and respond to their own reviews. Competitor Tracking requires pulling and processing external review data for up to 5 additional businesses — that&apos;s the infrastructure cost that moves it to GigaChad. At $79/month on annual ($99/month monthly), it&apos;s the tier that makes sense when local rank directly affects your revenue.
            </p>
            <Link
              href="/pricing"
              className="inline-flex items-center text-sm font-semibold text-[#F5B84B] hover:text-[#e5a93b] transition-colors"
            >
              See all plan features →
            </Link>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* FINAL CTA */}
      <section className="px-4 sm:px-6 md:px-12 py-20 sm:py-28">
        <div className="max-w-3xl mx-auto text-center">
          <h2
            className="font-serif text-3xl sm:text-4xl md:text-5xl mb-5"
            style={GRADIENT_HEADING}
          >
            Stop checking Google Maps manually.
          </h2>
          <p className="text-gray-400 text-base sm:text-lg mb-10">
            Join the waitlist. Competitor Tracking goes live when the GBP API does — estimated July 23.
          </p>
          <Link
            href="/waitlist"
            className="inline-block bg-[#F5B84B] text-black rounded-full px-7 py-3.5 text-sm font-bold hover:bg-[#e5a93b] transition-colors"
          >
            Join the waitlist
          </Link>
        </div>
      </section>

      <SiteFooter />
    </div>
  )
}
