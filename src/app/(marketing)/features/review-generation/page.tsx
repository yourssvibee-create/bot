import type { Metadata } from 'next'
import Link from 'next/link'
import { QrCode, MessageSquare, Sparkles, Check } from 'lucide-react'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import SunEffect from '@/components/home/SunEffect'

export const metadata: Metadata = {
  title: 'Review Generation — Get More Google Reviews on Autopilot | Ominvo',
  description: 'Most review tools start when a review lands. Ominvo can start before — QR codes at the counter, pre-filled SMS after the service. Built for GigaChad.',
  openGraph: {
    title: 'Review Generation — Ominvo',
    description: 'Most review tools start when a review lands. Ominvo can start before — QR codes at the counter, pre-filled SMS after the service. Built for GigaChad.',
    url: 'https://ominvo.com',
    siteName: 'Ominvo',
    images: [{ url: '/brand/ominvo-logo-stacked.svg', width: 1000, height: 1000 }],
    type: 'website',
  },
  twitter: {
    card: 'summary_large_image',
    title: 'Review Generation — Ominvo',
    description: 'Most review tools start when a review lands. Ominvo can start before — QR codes at the counter, pre-filled SMS after the service. Built for GigaChad.',
    images: ['/brand/ominvo-logo-stacked.svg'],
  },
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

export default function ReviewGenerationPage() {
  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      {/* HERO */}
      <section className="relative px-4 sm:px-6 md:px-12 pt-20 sm:pt-28 pb-16 sm:pb-20 overflow-hidden">
        <SunEffect />
        <div className="relative z-10 max-w-4xl mx-auto text-center">
          <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] font-medium mb-4">
            Features · Review Generation
          </p>
          <h1
            className="font-serif text-4xl sm:text-5xl md:text-6xl leading-tight mb-6"
            style={GRADIENT_HEADING}
          >
            The reviews you&apos;re not getting
          </h1>
          <p className="text-gray-400 text-base sm:text-lg max-w-2xl mx-auto mb-8 leading-relaxed">
            Most review tools start the moment a review lands on Google. By then, you&apos;ve already missed every customer who left happy and silent. Ominvo&apos;s GigaChad tier starts earlier — the QR code on the counter, the SMS after the appointment — so the loop begins at the customer, not at Google.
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
              Compare plans
            </Link>
          </div>
          <div className="inline-flex items-center bg-white/[0.04] border border-white/[0.08] rounded-full px-4 py-1.5">
            <span className="text-xs text-gray-400">
              QR codes live today on GigaChad · SMS launching with Twilio after beta
            </span>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* THE REVIEW FLOW */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-4">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">
              How reviews reach you
            </p>
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              Where each tier enters the loop
            </h2>
            <p className="mt-3 text-sm text-white/70">
              Five steps from customer experience to AI-drafted reply. Chad joins at step 3. GigaChad joins at step 1.
            </p>
          </div>

          <div className="mt-12 overflow-x-auto pb-6">
            <div className="min-w-[720px] sm:min-w-0 px-4 sm:px-0">
              <svg
                viewBox="0 0 1000 320"
                className="w-full h-auto"
                role="img"
                aria-label="Review flow diagram showing five steps from customer experience to AI reply, with Chad starting at step 3 and GigaChad starting at step 1"
              >
                {/* Connecting line */}
                <line x1="100" y1="120" x2="900" y2="120" stroke="rgba(255,255,255,0.12)" strokeWidth="2" strokeDasharray="4 4" />

                {/* GigaChad differentiator line - gold accent from step 1 to step 2 */}
                <line x1="100" y1="120" x2="300" y2="120" stroke="#D4A24E" strokeWidth="2" />

                {/* Step 1 */}
                <g>
                  <circle cx="100" cy="120" r="32" fill="#0A0A0A" stroke="#D4A24E" strokeWidth="2" />
                  <text x="100" y="127" textAnchor="middle" fill="#D4A24E" fontSize="16" fontWeight="600">1</text>
                  <text x="100" y="180" textAnchor="middle" fill="white" fontSize="13" fontWeight="600">Customer</text>
                  <text x="100" y="198" textAnchor="middle" fill="rgba(255,255,255,0.6)" fontSize="11">has the experience</text>
                </g>

                {/* Step 2 — the differentiator (animate-pulse via class) */}
                <g className="animate-pulse">
                  <circle cx="300" cy="120" r="36" fill="#D4A24E" />
                  <circle cx="300" cy="120" r="44" fill="none" stroke="#D4A24E" strokeWidth="1" opacity="0.4" />
                  <text x="300" y="127" textAnchor="middle" fill="#0A0A0A" fontSize="16" fontWeight="700">2</text>
                  <text x="300" y="180" textAnchor="middle" fill="#D4A24E" fontSize="13" fontWeight="600">Ask for review</text>
                  <text x="300" y="198" textAnchor="middle" fill="rgba(212,162,78,0.7)" fontSize="11">QR code · SMS</text>
                </g>

                {/* Step 3 */}
                <g>
                  <circle cx="500" cy="120" r="32" fill="#0A0A0A" stroke="rgba(255,255,255,0.4)" strokeWidth="2" />
                  <text x="500" y="127" textAnchor="middle" fill="white" fontSize="16" fontWeight="600">3</text>
                  <text x="500" y="180" textAnchor="middle" fill="white" fontSize="13" fontWeight="600">Review posted</text>
                  <text x="500" y="198" textAnchor="middle" fill="rgba(255,255,255,0.6)" fontSize="11">on Google</text>
                </g>

                {/* Step 4 */}
                <g>
                  <circle cx="700" cy="120" r="32" fill="#0A0A0A" stroke="rgba(255,255,255,0.4)" strokeWidth="2" />
                  <text x="700" y="127" textAnchor="middle" fill="white" fontSize="16" fontWeight="600">4</text>
                  <text x="700" y="180" textAnchor="middle" fill="white" fontSize="13" fontWeight="600">Ominvo alerts</text>
                  <text x="700" y="198" textAnchor="middle" fill="rgba(255,255,255,0.6)" fontSize="11">in real time</text>
                </g>

                {/* Step 5 */}
                <g>
                  <circle cx="900" cy="120" r="32" fill="#0A0A0A" stroke="rgba(255,255,255,0.4)" strokeWidth="2" />
                  <text x="900" y="127" textAnchor="middle" fill="white" fontSize="16" fontWeight="600">5</text>
                  <text x="900" y="180" textAnchor="middle" fill="white" fontSize="13" fontWeight="600">Reply with AI</text>
                  <text x="900" y="198" textAnchor="middle" fill="rgba(255,255,255,0.6)" fontSize="11">one click</text>
                </g>

                {/* Chad entry marker — points at step 3 */}
                <g>
                  <line x1="500" y1="64" x2="500" y2="80" stroke="rgba(255,255,255,0.5)" strokeWidth="1" />
                  <text x="500" y="56" textAnchor="middle" fill="rgba(255,255,255,0.7)" fontSize="11" fontWeight="600" letterSpacing="0.05em">CHAD ENTERS HERE</text>
                </g>

                {/* GigaChad entry marker — points at step 1 */}
                <g>
                  <line x1="100" y1="64" x2="100" y2="80" stroke="#D4A24E" strokeWidth="1" />
                  <text x="100" y="56" textAnchor="middle" fill="#D4A24E" fontSize="11" fontWeight="600" letterSpacing="0.05em">GIGACHAD ENTERS HERE</text>
                </g>
              </svg>
            </div>
          </div>

          <p className="max-w-2xl mx-auto text-white/70 text-sm text-center">
            The earlier you enter the loop, the more reviews you get. The Chad tier makes you faster and smarter at everything that happens after step 3. GigaChad adds steps 1 and 2.
          </p>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* CHAD vs GIGACHAD */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-4">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">
              Tier difference
            </p>
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              Reactive vs proactive — on this one dimension
            </h2>
            <p className="mt-3 text-sm text-white/70">
              Both tiers run the same review-management engine after a review lands. Only GigaChad acts before.
            </p>
          </div>

          <div className="grid md:grid-cols-2 gap-6 mt-12">
            {/* Chad card */}
            <div className="bg-[#080808] border border-white/10 rounded-xl p-8">
              <p className="text-xs uppercase tracking-wider text-white/50 mb-4">Chad — Reactive</p>
              <h3 className="font-serif text-2xl text-white mb-6">You get what comes in</h3>
              <ul className="space-y-4">
                {[
                  'Reviews show up when customers remember to leave one',
                  'Average SMB sees a handful per month, mostly skewed extremes',
                  'Ominvo replies faster, surfaces patterns, alerts you instantly',
                  "Everything you'd expect from a review-management tool — done better",
                ].map((item) => (
                  <li key={item} className="flex items-start gap-3">
                    <Check className="h-4 w-4 text-white/40 flex-shrink-0 mt-0.5" />
                    <span className="text-sm text-gray-400 leading-relaxed">{item}</span>
                  </li>
                ))}
              </ul>
              <p className="mt-8 text-xs text-white/40">Good. Predictable. Won&apos;t change the volume.</p>
            </div>

            {/* GigaChad card */}
            <div className="relative bg-[#0e0a05] border border-amber-400/30 rounded-xl p-8">
              <Sparkles className="absolute top-6 right-6 h-4 w-4 text-amber-400" aria-hidden="true" />
              <p className="text-xs uppercase tracking-wider text-amber-400/80 mb-4">GigaChad — Proactive</p>
              <h3 className="font-serif text-2xl mb-6" style={GRADIENT_HEADING}>You create the inbound</h3>
              <ul className="space-y-4">
                {[
                  'Everything in Chad — same engine, same speed, same AI',
                  'Plus QR codes for the counter, receipt, table tent, door',
                  'Plus pre-filled SMS templates to send after each appointment',
                  'You decide when to ask — your best moments, your best customers',
                ].map((item) => (
                  <li key={item} className="flex items-start gap-3">
                    <Check className="h-4 w-4 text-amber-400 flex-shrink-0 mt-0.5" />
                    <span className="text-sm text-gray-300 leading-relaxed">
                      {item}
                      {item === 'Plus pre-filled SMS templates to send after each appointment' && (
                        <span className="ml-2 text-[10px] font-medium px-1.5 py-0.5 rounded-full bg-white/10 text-white/50 align-middle">Coming soon</span>
                      )}
                    </span>
                  </li>
                ))}
              </ul>
              <p className="mt-8 text-xs text-amber-400/60">Reviews go from &apos;what we got this month&apos; to &apos;what we asked for this week.&apos;</p>
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* THE TWO ASK METHODS */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-4">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">
              How the ask works
            </p>
            <h2 className="font-serif text-3xl sm:text-4xl" style={GRADIENT_HEADING}>
              Two ways to ask. Both land on Google.
            </h2>
            <p className="mt-3 text-sm text-white/70">
              QR for the counter. SMS for after the appointment. Both point to the same review link — your real Google review form, no app downloads, no extra clicks.
            </p>
          </div>

          <div className="grid md:grid-cols-2 gap-8 mt-12">
            {/* QR Mockup Card */}
            <div className="rounded-2xl border border-white/10 bg-[#0A0A0A] p-8">
              <div className="flex items-center gap-2">
                <QrCode className="h-5 w-5 text-amber-400" aria-hidden="true" />
                <span className="text-sm font-semibold text-white">QR Code</span>
              </div>

              <div className="relative mt-6 mx-auto w-48 h-48 rounded-xl bg-white p-3">
                <svg viewBox="0 0 100 100" className="w-full h-full">
                  {/* Top-left anchor */}
                  <rect x="6" y="6" width="20" height="20" fill="#0A0A0A" />
                  <rect x="10" y="10" width="12" height="12" fill="white" />
                  <rect x="13" y="13" width="6" height="6" fill="#0A0A0A" />
                  {/* Top-right anchor */}
                  <rect x="74" y="6" width="20" height="20" fill="#0A0A0A" />
                  <rect x="78" y="10" width="12" height="12" fill="white" />
                  <rect x="81" y="13" width="6" height="6" fill="#0A0A0A" />
                  {/* Bottom-left anchor */}
                  <rect x="6" y="74" width="20" height="20" fill="#0A0A0A" />
                  <rect x="10" y="78" width="12" height="12" fill="white" />
                  <rect x="13" y="81" width="6" height="6" fill="#0A0A0A" />
                  {/* Scattered data pixels */}
                  <rect x="34" y="10" width="4" height="4" fill="#0A0A0A" />
                  <rect x="42" y="10" width="4" height="4" fill="#0A0A0A" />
                  <rect x="54" y="14" width="4" height="4" fill="#0A0A0A" />
                  <rect x="34" y="22" width="4" height="4" fill="#0A0A0A" />
                  <rect x="46" y="22" width="4" height="4" fill="#0A0A0A" />
                  <rect x="62" y="22" width="4" height="4" fill="#0A0A0A" />
                  <rect x="10" y="34" width="4" height="4" fill="#0A0A0A" />
                  <rect x="22" y="34" width="4" height="4" fill="#0A0A0A" />
                  <rect x="38" y="34" width="4" height="4" fill="#0A0A0A" />
                  <rect x="50" y="34" width="4" height="4" fill="#0A0A0A" />
                  <rect x="66" y="34" width="4" height="4" fill="#0A0A0A" />
                  <rect x="78" y="34" width="4" height="4" fill="#0A0A0A" />
                  <rect x="14" y="46" width="4" height="4" fill="#0A0A0A" />
                  <rect x="30" y="46" width="4" height="4" fill="#0A0A0A" />
                  <rect x="46" y="46" width="4" height="4" fill="#0A0A0A" />
                  <rect x="58" y="46" width="4" height="4" fill="#0A0A0A" />
                  <rect x="74" y="46" width="4" height="4" fill="#0A0A0A" />
                  <rect x="86" y="46" width="4" height="4" fill="#0A0A0A" />
                  <rect x="10" y="58" width="4" height="4" fill="#0A0A0A" />
                  <rect x="26" y="58" width="4" height="4" fill="#0A0A0A" />
                  <rect x="42" y="58" width="4" height="4" fill="#0A0A0A" />
                  <rect x="54" y="58" width="4" height="4" fill="#0A0A0A" />
                  <rect x="70" y="58" width="4" height="4" fill="#0A0A0A" />
                  <rect x="34" y="74" width="4" height="4" fill="#0A0A0A" />
                  <rect x="46" y="74" width="4" height="4" fill="#0A0A0A" />
                  <rect x="62" y="74" width="4" height="4" fill="#0A0A0A" />
                  <rect x="38" y="86" width="4" height="4" fill="#0A0A0A" />
                  <rect x="50" y="86" width="4" height="4" fill="#0A0A0A" />
                  <rect x="66" y="86" width="4" height="4" fill="#0A0A0A" />
                  <rect x="82" y="86" width="4" height="4" fill="#0A0A0A" />
                </svg>
                {/* Subtle shimmer overlay */}
                <div className="absolute inset-0 rounded-xl bg-gradient-to-br from-amber-400/0 via-amber-400/10 to-amber-400/0 animate-pulse pointer-events-none" />
              </div>

              <p className="mt-4 text-center font-mono text-xs text-white/40">ominvo.com/r/your-business</p>

              <ul className="mt-6 space-y-2">
                <li className="text-sm text-gray-400">Print on receipt paper, table tents, business cards</li>
                <li className="text-sm text-gray-400">Each business gets one unique link — never expires</li>
              </ul>
            </div>

            {/* SMS Mockup Card */}
            <div className="rounded-2xl border border-white/10 bg-[#0A0A0A] p-8">
              <div className="flex items-center gap-2">
                <MessageSquare className="h-5 w-5 text-amber-400" aria-hidden="true" />
                <span className="text-sm font-semibold text-white">SMS template</span>
              </div>

              <div className="mt-6 mx-auto max-w-xs rounded-2xl border border-white/10 bg-[#0A0A0A] p-4 shadow-2xl">
                <div className="flex items-center justify-between mb-3 pb-3 border-b border-white/5">
                  <div className="flex items-center gap-2">
                    <div className="w-2 h-2 rounded-full bg-emerald-400" />
                    <span className="text-xs text-white/60 font-medium">Maria&apos;s Salon</span>
                  </div>
                  <span className="text-[10px] text-white/30">2:14 PM</span>
                </div>
                <div className="space-y-2">
                  <div className="rounded-2xl rounded-tl-sm bg-white/5 px-3 py-2 max-w-[90%]">
                    <p className="text-xs text-white/80 leading-relaxed">
                      Hi Sarah — thanks for coming in today. If you have 20 seconds, we&apos;d love a quick Google review:
                    </p>
                    <p className="text-xs text-amber-400 mt-1 underline">
                      ominvo.com/r/marias-salon
                    </p>
                  </div>
                  <p className="text-[10px] text-white/30 text-center">Sent via iMessage</p>
                </div>
              </div>

              <ul className="mt-6 space-y-2">
                <li className="text-sm text-gray-400">Pre-filled with your business name and review link</li>
                <li className="text-sm text-gray-400">Send 30 minutes after the appointment — peak response window</li>
              </ul>
            </div>
          </div>
        </div>
      </section>

      {GOLD_DIVIDER}

      {/* TIER CALLOUT */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-3xl mx-auto">
          <div className="bg-[#161616] border border-[#F5B84B]/25 rounded-2xl p-8 sm:p-10">
            <h2 className="font-serif text-2xl sm:text-3xl text-white mb-4">
              Included with GigaChad.
            </h2>
            <p className="text-gray-400 text-sm leading-relaxed mb-3">
              Review Generation is the GigaChad differentiator. It&apos;s not in Chad. It&apos;s not in Noob. It&apos;s the proactive layer that turns review management into review growth.
            </p>
            <p className="text-gray-500 text-xs leading-relaxed mb-6">
              $79/mo billed annually · $99/mo billed monthly · SMS launches with Twilio rollout after beta. QR codes are live the day you sign up.
            </p>
            <Link
              href="/pricing"
              className="inline-flex items-center text-sm font-semibold text-[#F5B84B] hover:text-[#e5a93b] transition-colors"
            >
              See all plans →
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
            Stop asking for reviews. Start getting them.
          </h2>
          <p className="text-gray-400 text-base sm:text-lg mb-10">
            Try it on your own Google reviews — free plan, no card. More platforms coming.
          </p>
          <Link
            href="/signup"
            className="inline-block bg-[#F5B84B] text-black rounded-full px-7 py-3.5 text-sm font-bold hover:bg-[#e5a93b] transition-colors"
          >
            Sign up
          </Link>
        </div>
      </section>

      <SiteFooter />
    </div>
  )
}
