'use client'

import Link from 'next/link'
import { Lock } from 'lucide-react'
import StatsBar from '@/components/dashboard/StatsBar'
import RoiCards from '@/components/dashboard/RoiCards'
import RatingTrend from '@/components/dashboard/RatingTrend'
import type { Review } from '@/types/reviews'

const NOW = new Date('2026-05-23T12:00:00Z')
const DAY = 86400000

function daysAgo(n: number) {
  return new Date(NOW.getTime() - n * DAY)
}

const REVIEWS: Review[] = [
  { id: 1, name: 'Sarah Mitchell', rating: 5, text: 'Absolutely love this place! The staff is incredibly warm and the results were amazing. Will definitely be coming back.', createdAt: daysAgo(2),  replied: true  },
  { id: 2, name: 'James Kowalski', rating: 2, text: 'Waited 45 minutes past my appointment. The service itself was okay but the time management needs serious work.',                createdAt: daysAgo(3),  replied: false },
  { id: 3, name: 'Emily Carter',   rating: 5, text: "Best salon experience I've had. Clean, professional, and the team really listens to what you want.",                             createdAt: daysAgo(5),  replied: true  },
  { id: 4, name: 'Tom Nguyen',     rating: 4, text: 'Good experience overall. The ambiance is great and staff is friendly. Pricing is a bit on the higher side.',                      createdAt: daysAgo(7),  replied: false },
  { id: 5, name: 'Rachel Burns',   rating: 1, text: "Very disappointed. My appointment was cancelled last minute with no explanation. Won't be returning.",                           createdAt: daysAgo(8),  replied: false },
  { id: 6, name: 'Marcus Webb',    rating: 5, text: 'Phenomenal service as always! They really go above and beyond for their customers.',                                             createdAt: daysAgo(14), replied: true  },
  { id: 7, name: 'Priya Sharma',   rating: 4, text: 'Friendly staff and solid service. Booking process could be smoother.',                                                           createdAt: daysAgo(38), replied: true  },
  { id: 8, name: 'David Park',     rating: 3, text: 'Average experience. Not bad, not great. The location is convenient at least.',                                                   createdAt: daysAgo(45), replied: true  },
]

interface Props {
  totalPostedReplies: number
  subscriptionTier: string
}

export default function DashboardClient({ totalPostedReplies, subscriptionTier }: Props) {
  return (
    <>
      <StatsBar reviews={REVIEWS} now={NOW} />
      {subscriptionTier === 'noob' ? (
        <div className="relative mb-8 rounded-2xl overflow-hidden">
          <div className="pointer-events-none select-none blur-[2px] opacity-40">
            <RoiCards totalPostedReplies={2} />
          </div>
          <div className="absolute inset-0 flex flex-col items-center justify-center bg-black/40 backdrop-blur-[2px] rounded-2xl z-10">
            <div className="w-10 h-10 rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/20 flex items-center justify-center mb-3">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#F5B84B" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
              </svg>
            </div>
            <p className="text-white text-sm font-semibold mb-1">Your Impact — Chad only</p>
            <p className="text-gray-400 text-xs mb-4 text-center max-w-[200px]">See how Ominvo is saving you time and protecting your revenue.</p>
            <a href="/settings" className="inline-flex items-center bg-white text-black rounded-full px-5 py-2 text-sm font-medium hover:bg-gray-100 transition-colors">
              Upgrade to Chad
            </a>
          </div>
        </div>
      ) : (
        <RoiCards totalPostedReplies={totalPostedReplies} />
      )}

      {subscriptionTier === 'noob' ? (
        <div className="relative mb-8 rounded-2xl overflow-hidden">
          <div className="pointer-events-none select-none blur-[2px] opacity-60">
            <RatingTrend reviews={REVIEWS} now={NOW} />
          </div>
          <div className="absolute inset-0 flex flex-col items-center justify-center bg-black/40 backdrop-blur-[2px] rounded-2xl z-10">
            <div className="w-10 h-10 rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/20 flex items-center justify-center mb-3">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#F5B84B" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
              </svg>
            </div>
            <p className="text-white text-sm font-semibold mb-1">Performance Analytics — Chad only</p>
            <p className="text-gray-400 text-xs mb-4 text-center max-w-[200px]">Rating trends, response rates, and your full performance breakdown.</p>
            <a href="/settings" className="inline-flex items-center bg-white text-black rounded-full px-5 py-2 text-sm font-medium hover:bg-gray-100 transition-colors">
              Upgrade to Chad
            </a>
          </div>
        </div>
      ) : (
        <RatingTrend reviews={REVIEWS} now={NOW} />
      )}

      {/* AI Insights */}
      {subscriptionTier === 'noob' ? (
        <div className="relative mb-8 rounded-2xl overflow-hidden">
          <div className="pointer-events-none select-none blur-[2px] opacity-60">
            <div className="mb-8">
              <div className="mb-5 pl-3 border-l-2 border-[#F5B84B]/40">
                <h2 className="text-white text-xl font-semibold">AI Insights</h2>
                <p className="text-gray-500 text-xs mt-0.5">Pattern detection across your reviews</p>
              </div>
              <div className="grid grid-cols-1 gap-3">
                <div className="bg-white/5 border border-white/10 border-l-2 border-l-red-500/40 rounded-2xl p-5 flex items-start gap-4">
                  <div className="flex-shrink-0 w-8 h-8 rounded-full bg-red-500/10 flex items-center justify-center mt-0.5">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#f87171" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-white text-sm font-medium mb-1">Recurring complaint detected</p>
                    <p className="text-gray-600 text-sm">Customers mention wait times in 3 of your last 5 negative reviews.</p>
                  </div>
                </div>
                <div className="bg-white/5 border border-white/10 border-l-2 border-l-emerald-500/40 rounded-2xl p-5 flex items-start gap-4">
                  <div className="flex-shrink-0 w-8 h-8 rounded-full bg-emerald-500/10 flex items-center justify-center mt-0.5">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#34d399" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="20 6 9 17 4 12"/></svg>
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-white text-sm font-medium mb-1">Consistent strength identified</p>
                    <p className="text-gray-600 text-sm">Staff friendliness mentioned positively in 8 of your last 10 reviews.</p>
                  </div>
                </div>
                <div className="bg-white/5 border border-white/10 border-l-2 border-l-[#F5B84B]/40 rounded-2xl p-5 flex items-start gap-4">
                  <div className="flex-shrink-0 w-8 h-8 rounded-full bg-[#F5B84B]/10 flex items-center justify-center mt-0.5">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#F5B84B" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-white text-sm font-medium mb-1">Trend to monitor</p>
                    <p className="text-gray-600 text-sm">Rating average dropped 0.4 stars over the last 30 days.</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
          <div className="absolute inset-0 flex flex-col items-center justify-center bg-black/40 backdrop-blur-[2px] rounded-2xl z-10">
            <div className="w-10 h-10 rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/20 flex items-center justify-center mb-3">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#F5B84B" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
              </svg>
            </div>
            <p className="text-white text-sm font-semibold mb-1">AI Insights — Chad only</p>
            <p className="text-gray-400 text-xs mb-4 text-center max-w-[200px]">Automatic pattern detection across all your reviews.</p>
            <a href="/settings" className="inline-flex items-center bg-white text-black rounded-full px-5 py-2 text-sm font-medium hover:bg-gray-100 transition-colors">
              Upgrade to Chad
            </a>
          </div>
        </div>
      ) : (
        <div className="mb-8">
          <div className="mb-5 pl-3 border-l-2 border-[#F5B84B]/40">
            <h2 className="text-white text-xl font-semibold">AI Insights</h2>
            <p className="text-gray-500 text-xs mt-0.5">Pattern detection across your reviews</p>
          </div>
          <div className="grid grid-cols-1 gap-3">
            <div className="bg-white/5 border border-white/10 border-l-2 border-l-red-500/40 rounded-2xl p-5 flex items-start gap-4">
              <div className="flex-shrink-0 w-8 h-8 rounded-full bg-red-500/10 flex items-center justify-center mt-0.5">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#f87171" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1">
                  <p className="text-white text-sm font-medium">Recurring complaint detected</p>
                  <span className="inline-flex items-center rounded-full bg-white/5 border border-white/10 px-2 py-0.5 text-[10px] text-gray-500">Needs action</span>
                </div>
                <p className="text-gray-600 text-sm">Available after Google Business Profile connects — Ominvo will surface patterns in your 1–3 star reviews automatically.</p>
              </div>
            </div>
            <div className="bg-white/5 border border-white/10 border-l-2 border-l-emerald-500/40 rounded-2xl p-5 flex items-start gap-4">
              <div className="flex-shrink-0 w-8 h-8 rounded-full bg-emerald-500/10 flex items-center justify-center mt-0.5">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#34d399" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="20 6 9 17 4 12"/></svg>
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1">
                  <p className="text-white text-sm font-medium">Consistent strength identified</p>
                  <span className="inline-flex items-center rounded-full bg-white/5 border border-white/10 px-2 py-0.5 text-[10px] text-gray-500">Highlight this</span>
                </div>
                <p className="text-gray-600 text-sm">Available after Google Business Profile connects — Ominvo will identify what customers consistently praise so you can double down on it.</p>
              </div>
            </div>
            <div className="bg-white/5 border border-white/10 border-l-2 border-l-[#F5B84B]/40 rounded-2xl p-5 flex items-start gap-4">
              <div className="flex-shrink-0 w-8 h-8 rounded-full bg-[#F5B84B]/10 flex items-center justify-center mt-0.5">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#F5B84B" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1">
                  <p className="text-white text-sm font-medium">Trend to monitor</p>
                  <span className="inline-flex items-center rounded-full bg-white/5 border border-white/10 px-2 py-0.5 text-[10px] text-gray-500">Watch this</span>
                </div>
                <p className="text-gray-600 text-sm">Available after Google Business Profile connects — Ominvo will flag emerging patterns before they become problems.</p>
              </div>
            </div>
          </div>
        </div>
      )}

      <div className="w-full h-px bg-gradient-to-r from-transparent via-[#F5B84B]/40 to-transparent my-6" />

      {/* Competitor Tracking */}
      {subscriptionTier === 'gigachad' ? (
        <div className="mb-8">
          <div className="mb-5 pl-3 border-l-2 border-[#F5B84B]/40">
            <h2 className="text-white text-xl font-semibold">Competitor Tracking</h2>
            <p className="text-gray-500 text-xs mt-0.5">How you stack up against nearby businesses</p>
          </div>
          <div className="bg-white/5 border border-white/10 rounded-2xl p-5">
            <p className="text-gray-500 text-sm">Available after Google Business Profile connects</p>
            <p className="text-gray-600 text-xs mt-1">Competitor data requires Google Places API — estimated ~July 23</p>
          </div>
        </div>
      ) : (
        <div className="relative mb-8 rounded-2xl overflow-hidden">
          <div className="pointer-events-none select-none blur-[2px] opacity-40">
            <div className="mb-8">
              <div className="mb-5 pl-3 border-l-2 border-[#F5B84B]/40">
                <h2 className="text-white text-xl font-semibold">Competitor Tracking</h2>
                <p className="text-gray-500 text-xs mt-0.5">How you stack up against nearby businesses</p>
              </div>
              <div className="grid grid-cols-1 gap-3">
                <div className="bg-white/5 border border-white/10 rounded-2xl p-5 flex items-center justify-between">
                  <span className="text-white text-sm">Bella&apos;s Salon</span>
                  <div className="flex items-center gap-3">
                    <span className="text-gray-400 text-sm">4.2 ★</span>
                    <span className="text-gray-500 text-xs">89 reviews</span>
                  </div>
                </div>
                <div className="bg-white/5 border border-white/10 rounded-2xl p-5 flex items-center justify-between">
                  <span className="text-white text-sm">The Style Co</span>
                  <div className="flex items-center gap-3">
                    <span className="text-gray-400 text-sm">3.8 ★</span>
                    <span className="text-gray-500 text-xs">42 reviews</span>
                  </div>
                </div>
                <div className="bg-white/5 border border-white/10 rounded-2xl p-5 flex items-center justify-between">
                  <span className="text-white text-sm">Luxe Cuts</span>
                  <div className="flex items-center gap-3">
                    <span className="text-gray-400 text-sm">4.5 ★</span>
                    <span className="text-gray-500 text-xs">127 reviews</span>
                  </div>
                </div>
                <div className="bg-white/5 border border-white/10 rounded-2xl p-5">
                  <p className="text-gray-400 text-sm">Your avg: 3.6 ★ vs area avg: 4.2 ★</p>
                </div>
              </div>
            </div>
          </div>
          <div className="absolute inset-0 flex flex-col items-center justify-center bg-black/40 backdrop-blur-[2px] rounded-2xl z-10">
            <div className="w-10 h-10 rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/20 flex items-center justify-center mb-3">
              <Lock className="w-5 h-5 text-gray-400" />
            </div>
            <p className="text-white text-sm font-semibold mb-1">GigaChad feature</p>
            <p className="text-gray-400 text-xs mb-4 text-center max-w-[200px]">See how you compare to competitors in your area.</p>
            <Link href="/settings" className="inline-flex items-center bg-white text-black rounded-full px-5 py-2 text-sm font-medium hover:bg-gray-100 transition-colors">
              Upgrade to GigaChad
            </Link>
          </div>
        </div>
      )}
    </>
  )
}
