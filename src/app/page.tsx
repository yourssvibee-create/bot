import { Instrument_Serif } from 'next/font/google';
import Image from 'next/image';
import Link from 'next/link';
import { Bell, Zap, TrendingUp, Shield } from 'lucide-react';

const instrumentSerif = Instrument_Serif({
  subsets: ['latin'],
  weight: '400',
  style: ['normal', 'italic'],
  variable: '--font-instrument',
});
import RoiCalculator from '@/components/home/RoiCalculator';
import MarketStats from '@/components/home/MarketStats';
import BeforeAfter from '@/components/home/BeforeAfter';
import ProductFlow from '@/components/home/ProductFlow';
import FeatureRows from '@/components/home/FeatureRows';
import ProductShowcase from '@/components/home/ProductShowcase';
import SmartTools from '@/components/home/SmartTools';
import TrustSection from '@/components/home/TrustSection';
// Testimonials component replaced inline below with beta feedback carousel
import Pricing from '@/components/home/Pricing';
import FAQ from '@/components/home/FAQ';
import FeaturedResources from '@/components/home/FeaturedResources';
import FloatingReviews from '@/components/home/FloatingReviews';
import SiteHeader from '@/components/home/SiteHeader';
import SiteFooter from '@/components/home/SiteFooter';
import CompetitorTabs from '@/components/home/CompetitorTabs';
import SunEffect from '@/components/home/SunEffect';

const Divider = () => (
  <div className="w-full h-px bg-gradient-to-r from-transparent via-[#F5B84B]/40 to-transparent" />
);

export default function Home() {
  return (
    <>
      <SiteHeader />

      <main
        className={instrumentSerif.variable}
        style={{ '--font-serif': 'var(--font-instrument)' } as React.CSSProperties}
      >
        {/* HERO */}
        <section className="relative overflow-hidden min-h-screen flex flex-col items-center justify-center bg-[#0A0A0A] pt-24 pb-20 px-4 sm:px-6 md:px-12">
          <SunEffect />

          <div className="relative" style={{ zIndex: 10 }}>
            <FloatingReviews />
          </div>

          {/* Hero content */}
          <div className="relative max-w-4xl mx-auto text-center w-full" style={{ zIndex: 10 }}>
            <p className="font-sans text-xs tracking-[0.2em] uppercase text-[#F5B84B] font-medium mb-8">
              AI REVIEW MANAGEMENT · BETA LAUNCHING JULY 23
            </p>
            <h1 className="font-serif text-4xl md:text-5xl font-bold leading-tight"
                style={{ background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent' }}>
              Every review answered.
              <br />
              <span style={{ background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent', opacity: 0.7 }}>Every customer won back.</span>
            </h1>
            <p className="font-sans text-gray-400 text-lg md:text-xl max-w-2xl mx-auto mt-6 leading-relaxed">
              Ominvo watches your Google reviews around the clock, drafts AI replies in your voice, and posts them in one click. Built for salons, restaurants, gyms, and dentists.
            </p>
            <div className="mt-10 flex gap-4 justify-center flex-wrap">
              <a
                href="/waitlist"
                target="_blank"
                rel="noopener noreferrer"
                className="bg-white text-black font-semibold px-8 py-3 rounded-full hover:bg-gray-100 transition-colors"
              >
                Join the waitlist
              </a>
              <a
                href="#how-it-works"
                className="border border-white/20 text-white px-8 py-3 rounded-full hover:bg-white/5 transition-colors"
              >
                See how it works
              </a>
            </div>

            {/* Product preview card */}
            <div
              className="mt-16 max-w-lg mx-auto w-full bg-white/5 border border-white/10 rounded-2xl p-5"
              style={{ boxShadow: '0 0 80px rgba(245,184,75,0.08)' }}
            >
              <div className="flex justify-between items-center mb-4">
                <span className="text-gray-400 text-sm">Google Reviews</span>
                <span className="flex items-center gap-2 text-xs text-[#F5B84B] bg-[#F5B84B]/10 border border-[#F5B84B]/20 rounded-full px-3 py-1">
                  <span className="w-2 h-2 rounded-full bg-[#F5B84B] animate-pulse inline-block" />
                  Live
                </span>
              </div>

              <div className="bg-white/5 rounded-xl p-4 mb-3">
                <div className="flex justify-between items-start">
                  <div>
                    <p className="text-[#F5B84B] text-sm">★★★★★</p>
                    <p className="text-white text-sm font-medium mt-1">Sarah M.</p>
                    <p className="text-gray-400 text-xs mt-1">Amazing haircut, love this place!</p>
                  </div>
                  <span className="text-xs bg-green-500/10 text-green-400 border border-green-500/20 rounded-full px-2 py-1 shrink-0 ml-3">
                    Replied
                  </span>
                </div>
              </div>

              <div className="bg-white/5 rounded-xl p-4">
                <div className="flex justify-between items-start mb-3">
                  <div>
                    <p className="text-[#F5B84B] text-sm">★★★</p>
                    <p className="text-white text-sm font-medium mt-1">Mike K.</p>
                    <p className="text-gray-400 text-xs mt-1">Waited 30 mins past my appointment...</p>
                  </div>
                  <span className="flex items-center gap-1 text-xs text-[#F5B84B] bg-[#F5B84B]/10 border border-[#F5B84B]/20 rounded-full px-2 py-1 shrink-0 ml-3">
                    ⏱ 2h 14m
                  </span>
                </div>
                <button
                  className="text-black bg-white text-xs font-semibold px-4 py-1.5 rounded-full w-full mt-2 cursor-default"
                  tabIndex={-1}
                >
                  Draft AI Reply
                </button>
              </div>
            </div>
          </div>
        </section>

        <Divider />

        {/* SOCIAL PROOF STRIP */}
        <section className="bg-[#0A0A0A] border-y border-white/5 py-8 px-4 sm:px-6 md:px-12 overflow-hidden">
          <div className="max-w-6xl mx-auto">
            <p className="text-center text-gray-600 text-xs uppercase tracking-widest mb-8">
              Trusted by businesses on
            </p>
            <div className="flex flex-wrap justify-center items-center gap-8 md:gap-16">
              <div className="flex items-center gap-2 opacity-40 hover:opacity-70 transition-opacity">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                  <path d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" fill="#4285F4"/>
                  <path d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" fill="#34A853"/>
                  <path d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" fill="#FBBC05"/>
                  <path d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" fill="#EA4335"/>
                </svg>
                <span className="text-white/50 text-sm font-medium">Google Reviews</span>
              </div>
              <div className="w-px h-4 bg-white/10 hidden md:block" />
              <div className="text-center">
                <p className="text-white/50 text-sm">Monitors your reviews</p>
                <p className="text-white/30 text-xs mt-1">24 hours a day, 7 days a week</p>
              </div>
              <div className="w-px h-4 bg-white/10 hidden md:block" />
              <div className="text-center">
                <p className="text-white/50 text-sm">AI replies powered by</p>
                <p className="text-[#F5B84B]/80 text-xs font-semibold mt-1">Advanced AI technology</p>
              </div>
              <div className="w-px h-4 bg-white/10 hidden md:block" />
              <div className="text-center">
                <p className="text-white/50 text-sm">Built for US small businesses</p>
                <p className="text-white/30 text-xs mt-1">Salons · Restaurants · Gyms · Dentists · Businesses</p>
              </div>
            </div>
          </div>
        </section>

        <Divider />

        {/* THE REALITY */}
        <section className="bg-[#0c0808] py-16 px-4 sm:px-6 md:px-12">
          <div className="max-w-6xl mx-auto">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-16 items-center">

              {/* LEFT: text statements */}
              <div>
                <p className="text-xs uppercase tracking-[0.15em] text-gray-500 mb-10">THE REALITY</p>
                <p className="font-serif text-4xl md:text-5xl text-white/90 leading-tight mb-10">
                  A 1-star review sits unanswered for three days.
                </p>
                <p className="font-serif text-3xl md:text-4xl text-white/50 leading-tight mb-10">
                  Your competitor replies in two hours.
                </p>
                <p className="font-serif text-2xl md:text-3xl text-white/30 leading-tight">
                  By then, four customers have already left.
                </p>
                <p className="mt-16 font-sans text-lg font-semibold text-[#F5B84B]">
                  Ominvo closes that gap automatically.
                </p>
              </div>

              {/* RIGHT: data visuals */}
              <div className="flex flex-col gap-6">

                {/* ITEM 1: SVG donut */}
                <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
                  <p className="text-white text-sm font-semibold mb-1">
                    Customer reaction to unanswered reviews
                  </p>
                  <p className="text-gray-600 text-xs mb-4">BrightLocal Consumer Survey, 2024</p>
                  <div className="grid grid-cols-2 gap-4 items-center">
                    <svg width="130" height="130" viewBox="0 0 130 130">
                      <circle cx="65" cy="65" r="48" fill="none" stroke="rgba(239,68,68,0.85)" strokeWidth="22" strokeDasharray="135.7 166.7" strokeDashoffset="41.6" transform="rotate(-90 65 65)"/>
                      <circle cx="65" cy="65" r="48" fill="none" stroke="rgba(251,146,60,0.85)" strokeWidth="22" strokeDasharray="84.4 218" strokeDashoffset="-94.1" transform="rotate(-90 65 65)"/>
                      <circle cx="65" cy="65" r="48" fill="none" stroke="rgba(234,179,8,0.85)" strokeWidth="22" strokeDasharray="51.2 251.2" strokeDashoffset="-178.5" transform="rotate(-90 65 65)"/>
                      <circle cx="65" cy="65" r="48" fill="none" stroke="rgba(255,255,255,0.15)" strokeWidth="22" strokeDasharray="30.2 272.2" strokeDashoffset="-229.7" transform="rotate(-90 65 65)"/>
                      <text x="65" y="60" textAnchor="middle" fill="white" fontSize="18" fontWeight="700">90%</text>
                      <text x="65" y="76" textAnchor="middle" fill="rgba(156,163,175,1)" fontSize="9">lost or reduced</text>
                    </svg>
                    <div className="flex flex-col gap-2">
                      <div className="flex items-center gap-2">
                        <span className="w-2.5 h-2.5 rounded-full bg-red-500 shrink-0" />
                        <span className="text-gray-400 text-xs">Switch to competitor</span>
                        <span className="text-white text-xs font-semibold ml-auto">45%</span>
                      </div>
                      <div className="flex items-center gap-2">
                        <span className="w-2.5 h-2.5 rounded-full bg-orange-400 shrink-0" />
                        <span className="text-gray-400 text-xs">Won&apos;t visit</span>
                        <span className="text-white text-xs font-semibold ml-auto">28%</span>
                      </div>
                      <div className="flex items-center gap-2">
                        <span className="w-2.5 h-2.5 rounded-full bg-yellow-500 shrink-0" />
                        <span className="text-gray-400 text-xs">Visit but spend less</span>
                        <span className="text-white text-xs font-semibold ml-auto">17%</span>
                      </div>
                      <div className="flex items-center gap-2">
                        <span className="w-2.5 h-2.5 rounded-full bg-white/20 shrink-0" />
                        <span className="text-gray-400 text-xs">Visit as normal</span>
                        <span className="text-white text-xs font-semibold ml-auto">10%</span>
                      </div>
                    </div>
                  </div>
                </div>

                {/* ITEM 2: Two mini stat cards */}
                <div className="grid grid-cols-2 gap-4">
                  <div className="bg-white/5 border border-white/10 rounded-xl p-4">
                    <p className="font-serif text-3xl text-[#F5B84B] font-bold">3.8</p>
                    <p className="text-gray-400 text-xs mt-1 leading-tight">
                      average days before a review gets a reply
                    </p>
                    <p className="text-gray-600 text-xs mt-2">BrightLocal 2024</p>
                  </div>
                  <div className="bg-white/5 border border-white/10 rounded-xl p-4">
                    <p className="font-serif text-3xl text-red-400 font-bold">63%</p>
                    <p className="text-gray-400 text-xs mt-1 leading-tight">
                      of 1–3 star reviews never receive a reply
                    </p>
                    <p className="text-gray-600 text-xs mt-2">ReviewTrackers 2024</p>
                  </div>
                </div>

                {/* ITEM 3: Horizontal bar chart */}
                <div className="bg-white/5 border border-white/10 rounded-xl p-5">
                  <p className="text-white text-xs font-semibold mb-4">Reply rate by business type</p>
                  <div className="flex flex-col gap-3">
                    <div className="flex items-center gap-3">
                      <span className="text-gray-400 text-xs w-24 shrink-0">Restaurants</span>
                      <div className="flex-1 bg-white/5 rounded-full h-2">
                        <div className="h-full rounded-full bg-red-500/60" style={{ width: '23%' }} />
                      </div>
                      <span className="text-gray-400 text-xs w-8 text-right">23%</span>
                    </div>
                    <div className="flex items-center gap-3">
                      <span className="text-gray-400 text-xs w-24 shrink-0">Hair salons</span>
                      <div className="flex-1 bg-white/5 rounded-full h-2">
                        <div className="h-full rounded-full bg-orange-400/60" style={{ width: '31%' }} />
                      </div>
                      <span className="text-gray-400 text-xs w-8 text-right">31%</span>
                    </div>
                    <div className="flex items-center gap-3">
                      <span className="text-gray-400 text-xs w-24 shrink-0">Gyms</span>
                      <div className="flex-1 bg-white/5 rounded-full h-2">
                        <div className="h-full rounded-full bg-red-500/60" style={{ width: '19%' }} />
                      </div>
                      <span className="text-gray-400 text-xs w-8 text-right">19%</span>
                    </div>
                    <div className="flex items-center gap-3">
                      <span className="text-gray-400 text-xs w-24 shrink-0">Dentists</span>
                      <div className="flex-1 bg-white/5 rounded-full h-2">
                        <div className="h-full rounded-full bg-orange-400/60" style={{ width: '27%' }} />
                      </div>
                      <span className="text-gray-400 text-xs w-8 text-right">27%</span>
                    </div>
                    <div className="flex items-center gap-3 bg-[#F5B84B]/5 border border-[#F5B84B]/10 rounded-lg px-3 py-2 mt-1">
                      <span className="text-[#F5B84B] text-xs font-semibold w-24 shrink-0">With Ominvo</span>
                      <div className="flex-1 bg-white/5 rounded-full h-2">
                        <div className="h-full rounded-full bg-[#F5B84B]" style={{ width: '92%' }} />
                      </div>
                      <span className="text-[#F5B84B] text-xs font-bold w-8 text-right">92%</span>
                    </div>
                  </div>
                </div>

              </div>
            </div>
          </div>
        </section>

        <Divider />

        {/* NUMBERS STRIP */}
        <section className="bg-[#111111] border-y border-white/10 py-14 px-4 sm:px-6 md:px-12">
          <div className="max-w-4xl mx-auto">
            <div className="grid grid-cols-1 md:grid-cols-3 divide-y md:divide-y-0 md:divide-x divide-white/10">
              <div className="text-center py-6 md:py-0 md:px-12">
                <p className="font-serif text-5xl font-bold text-[#F5B84B] leading-none">22%</p>
                <p className="font-sans text-gray-400 text-sm mt-3 leading-relaxed">
                  of customers lost to<br />unanswered reviews
                </p>
              </div>
              <div className="text-center py-6 md:py-0 md:px-12">
                <p className="font-serif text-5xl font-bold text-[#F5B84B] leading-none">9%</p>
                <p className="font-sans text-gray-400 text-sm mt-3 leading-relaxed">
                  more revenue from<br />just one extra star
                </p>
              </div>
              <div className="text-center py-6 md:py-0 md:px-12">
                <p className="font-serif text-5xl font-bold text-[#F5B84B] leading-none">4 hrs</p>
                <p className="font-sans text-gray-400 text-sm mt-3 leading-relaxed">
                  saved monthly<br />with AI replies
                </p>
              </div>
            </div>
          </div>
        </section>

        <Divider />

        <MarketStats />

        <Divider />

        <BeforeAfter />

        <Divider />

        <ProductFlow />

        <Divider />

        {/* ROI CALCULATOR */}
        <section className="bg-[#0A0A0A] py-16 px-4 sm:px-6 md:px-12">
          <div className="max-w-2xl mx-auto text-center">
            <p className="text-xs tracking-[0.2em] uppercase text-gray-500">
              YOUR ROI
            </p>
            <h2 className="font-serif text-4xl text-white mt-4 mb-4">
              See what one star is worth.
            </h2>
            <p className="font-sans text-gray-400 mb-12">
              Enter your monthly revenue. We do the math.
            </p>
            <RoiCalculator />
            <Link
              href="/roi-calculator"
              className="inline-block mt-6 text-sm text-[#F5B84B] hover:text-[#e5a93b] transition-colors"
            >
              See the full calculator →
            </Link>
          </div>
        </section>

        <Divider />

        <ProductShowcase />

        <Divider />

        <FeatureRows />

        <Divider />

        <SmartTools />

        <Divider />

        {/* WHAT YOU GET */}
        <section className="bg-[#111111] py-20 px-4 sm:px-6 md:px-12">
          <div className="max-w-5xl mx-auto">
            <p className="text-center text-xs tracking-[0.2em] uppercase text-gray-500">
              WHAT YOU GET
            </p>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-5 mt-14">
              <div className="bg-[#1c1c1c] border border-white/[0.14] rounded-2xl p-6 group hover:border-white/20 hover:bg-white/[0.07] transition-all duration-300 cursor-default">
                <Bell size={22} className="text-[#F5B84B] mb-4" />
                <h3 className="text-white font-semibold text-base mb-2">Instant review alerts</h3>
                <p className="text-gray-400 text-sm leading-relaxed">
                  Never miss a review again. Ominvo monitors your Google Business Profile around the clock and sends you an email the moment a new review appears — including the full text, star rating, and a direct reply link.
                </p>
                <div className="border-t border-white/5 mt-5 pt-4 flex items-center gap-2">
                  <span className="text-[#F5B84B] font-bold text-lg font-serif">&lt; 60 sec</span>
                  <span className="text-gray-600 text-xs">detection time</span>
                </div>
              </div>

              <div className="bg-[#1c1c1c] border border-white/[0.14] rounded-2xl p-6 group hover:border-white/20 hover:bg-white/[0.07] transition-all duration-300 cursor-default">
                <Zap size={22} className="text-[#F5B84B] mb-4" />
                <h3 className="text-white font-semibold text-base mb-2">AI replies in your voice</h3>
                <p className="text-gray-400 text-sm leading-relaxed">
                  AI reads the review, understands the context, and drafts a reply that sounds like you wrote it — not a robot. Personalised, professional, and ready to post. Edit anything or post straight away.
                </p>
                <div className="border-t border-white/5 mt-5 pt-4 flex items-center gap-2">
                  <span className="text-[#F5B84B] font-bold text-lg font-serif">8–12 sec</span>
                  <span className="text-gray-600 text-xs">to generate reply</span>
                </div>
              </div>

              <div className="bg-[#1c1c1c] border border-white/[0.14] rounded-2xl p-6 group hover:border-white/20 hover:bg-white/[0.07] transition-all duration-300 cursor-default">
                <TrendingUp size={22} className="text-[#F5B84B] mb-4" />
                <h3 className="text-white font-semibold text-base mb-2">Reply rate analytics</h3>
                <p className="text-gray-400 text-sm leading-relaxed">
                  See your reply rate, rating trend, and average response time on your dashboard. Businesses in the top 10% of their category reply to over 95% of reviews. We show you exactly where you stand.
                </p>
                <div className="border-t border-white/5 mt-5 pt-4 flex items-center gap-2">
                  <span className="text-[#F5B84B] font-bold text-lg font-serif">Top 10%</span>
                  <span className="text-gray-600 text-xs">reply at 95%+ rate</span>
                </div>
              </div>

              <div className="bg-[#1c1c1c] border border-white/[0.14] rounded-2xl p-6 group hover:border-white/20 hover:bg-white/[0.07] transition-all duration-300 cursor-default">
                <Shield size={22} className="text-[#F5B84B] mb-4" />
                <h3 className="text-white font-semibold text-base mb-2">Start free, scale when ready</h3>
                <p className="text-gray-400 text-sm leading-relaxed">
                  The Noob plan is free forever — 10 reviews and 5 AI replies per month, no credit card required. When you&apos;re ready to go unlimited, Chad is $30 a month. Cancel any time. No contracts.
                </p>
                <div className="border-t border-white/5 mt-5 pt-4 flex items-center gap-2">
                  <span className="text-[#F5B84B] font-bold text-lg font-serif">Free</span>
                  <span className="text-gray-600 text-xs">to start</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        <Divider />

        <TrustSection />

        <Divider />

        {/* BETA FEEDBACK CAROUSEL */}
        {(() => {
          const BETA_CARDS = [
            { quote: "I didn't know I had a 2-star review sitting there for three weeks.", type: 'Salon owner' },
            { quote: "Replying to reviews used to take me 20 minutes. I kept putting it off.", type: 'Restaurant owner' },
            { quote: "A competitor responded to a bad review within an hour. I never even saw mine.", type: 'Auto shop owner' },
            { quote: "I thought my Google rating was fine until a customer told me it dropped.", type: 'Gym owner' },
            { quote: "I don't have time to check Google every day. That's the whole problem.", type: 'Med spa owner' },
            { quote: "My receptionist was supposed to handle reviews. Nobody was handling reviews.", type: 'Dental office' },
            { quote: "One bad review with no reply cost me — I could see it in the booking drop.", type: 'Hair salon' },
            { quote: "I had no idea how often people mention us online until I started paying attention.", type: 'Home services' },
            { quote: "Setting up took less time than I expected. That was a nice surprise.", type: 'Restaurant owner' },
            { quote: "I want to reply but I never know what to say to a 1-star review.", type: 'Gym owner' },
          ]
          return (
            <section className="bg-[#0A0A0A] py-20">
              <style>{`
                @keyframes scroll-left {
                  from { transform: translateX(0); }
                  to { transform: translateX(-50%); }
                }
              `}</style>
              <div className="max-w-5xl mx-auto px-4 sm:px-6 md:px-12 text-center mb-12">
                <p className="font-sans text-xs tracking-[0.2em] uppercase text-[#F5B84B] font-medium mb-4">
                  EARLY SIGNALS
                </p>
                <h2 className="font-serif text-4xl md:text-5xl text-white font-bold leading-tight mb-4">
                  What we&apos;re hearing from beta users.
                </h2>
                <p className="font-sans text-gray-500 text-sm max-w-xl mx-auto">
                  We&apos;re in beta. No paid customers yet — these are real pain points from business owners we spoke to while building Ominvo.
                </p>
                <Link
                  href="/testimonials"
                  className="inline-block mt-6 text-sm text-[#F5B84B] hover:text-[#e5a93b] transition-colors"
                >
                  View all feedback →
                </Link>
              </div>
              <div
                className="relative overflow-hidden group"
                style={{
                  maskImage: 'linear-gradient(to right, transparent 0%, black 8%, black 92%, transparent 100%)',
                  WebkitMaskImage: 'linear-gradient(to right, transparent 0%, black 8%, black 92%, transparent 100%)',
                }}
              >
                <div
                  className="flex w-fit group-hover:[animation-play-state:paused]"
                  style={{ animation: 'scroll-left 80s linear infinite' }}
                >
                  {[...BETA_CARDS, ...BETA_CARDS].map((card, i) => (
                    <div
                      key={i}
                      className="bg-white/5 border border-white/10 rounded-xl p-6 flex-shrink-0 mx-3"
                      style={{ width: '320px' }}
                    >
                      <p className="text-white text-sm italic leading-relaxed mb-4">&ldquo;{card.quote}&rdquo;</p>
                      <span className="text-xs font-medium text-[#F5B84B] bg-[#F5B84B]/10 px-2.5 py-1 rounded-full">
                        {card.type}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </section>
          )
        })()}

        <Divider />

        <FAQ />

        <Divider />

        <FeaturedResources />

        <Divider />

        <Pricing />

        <Divider />
        <CompetitorTabs />
        <Divider />

        {/* WAITLIST CTA */}
        <section className="bg-[#0A0A0A] py-20 px-4 sm:px-6 md:px-12 text-center">
          <Image
            src="/brand/ominvo-mark.svg"
            width={44}
            height={44}
            alt="Ominvo"
            className="mx-auto mb-10"
          />
          <h2 className="font-serif text-5xl md:text-6xl text-white font-bold leading-tight">
            Beta launches
            <br />
            <span className="text-[#F5B84B]">July 23.</span>
          </h2>
          <p className="font-sans text-gray-400 text-lg mt-6 max-w-md mx-auto leading-relaxed">
            10 businesses get early access. Join the waitlist and be first in line.
          </p>
          <a
            href="/waitlist"
            target="_blank"
            rel="noopener noreferrer"
            className="bg-white text-black font-semibold text-lg px-10 py-4 rounded-full hover:bg-gray-100 transition-colors inline-block mt-10"
          >
            Join the waitlist →
          </a>
          <p className="mt-6 text-gray-600 text-sm">
            Free to join. No credit card. No spam.
          </p>
        </section>
      </main>

      <SiteFooter />
    </>
  );
}
