'use client'

import { useState, Fragment } from 'react'
import { ChevronDown, Shield, Lock, Clock, Heart } from 'lucide-react'

type FeatureRow = {
  name: string
  noob: string | boolean
  chad: string | boolean
  gigachad: string | boolean
}

type FeatureCategory = {
  title: string
  rows: FeatureRow[]
}

const FEATURE_CATEGORIES: FeatureCategory[] = [
  {
    title: 'Reviews & Replies',
    rows: [
      { name: 'Reviews tracked per month', noob: '10', chad: 'Unlimited', gigachad: 'Unlimited' },
      { name: 'AI replies per month', noob: '5', chad: 'Unlimited', gigachad: 'Unlimited' },
      { name: 'AI replies in your voice', noob: false, chad: true, gigachad: true },
      { name: 'AI tone learning (auto)', noob: false, chad: false, gigachad: true },
      { name: 'One-tap approval queue', noob: false, chad: false, gigachad: true },
    ],
  },
  {
    title: 'Platforms Supported',
    rows: [
      { name: 'Google reviews', noob: true, chad: true, gigachad: true },
      { name: 'Facebook reviews', noob: false, chad: 'Coming soon', gigachad: 'Coming soon' },
      { name: 'Trustpilot reviews', noob: false, chad: 'Coming soon', gigachad: 'Coming soon' },
      { name: 'Review generation (QR + SMS)', noob: false, chad: false, gigachad: true },
    ],
  },
  {
    title: 'Alerts & Notifications',
    rows: [
      { name: 'Instant email alerts', noob: false, chad: true, gigachad: true },
      { name: 'Granular alert filters', noob: false, chad: true, gigachad: true },
      { name: 'Digest preferences (daily / weekly)', noob: false, chad: true, gigachad: true },
      { name: 'Monthly report card email', noob: false, chad: false, gigachad: true },
    ],
  },
  {
    title: 'Analytics & Insights',
    rows: [
      { name: 'Basic dashboard', noob: true, chad: true, gigachad: true },
      { name: 'Full analytics (ROI, trends)', noob: false, chad: true, gigachad: true },
      { name: 'Competitor tracking', noob: false, chad: false, gigachad: true },
    ],
  },
  {
    title: 'Team & Support',
    rows: [
      { name: 'Team seats', noob: '1', chad: '1', gigachad: '3' },
      { name: 'Email support', noob: true, chad: true, gigachad: true },
      { name: 'Priority support', noob: false, chad: false, gigachad: true },
    ],
  },
]

const FAQS: { q: string; a: string }[] = [
  {
    q: 'Can I cancel anytime?',
    a: 'Yes. Cancel from your settings or the Stripe customer portal. You keep access until the end of your current billing cycle.',
  },
  {
    q: 'Do you offer refunds?',
    a: "No. All payments are final, including day one. Cancellation stops future charges but does not refund past ones. Try the free Noob tier first if you're unsure.",
  },
  {
    q: 'What happens if I downgrade?',
    a: 'Downgrade takes effect immediately. You lose access to features above the new tier as soon as the change is processed. There is no grace period.',
  },
  {
    q: 'Is there a free trial?',
    a: "Noob is free forever — 10 reviews and 5 AI replies per month, no credit card required. It's the trial. Upgrade to Chad or GigaChad whenever you're ready.",
  },
  {
    q: 'When will annual billing be available?',
    a: "After public launch. Annual billing will save up to 33% compared to monthly. Join the waitlist to be notified when it's ready.",
  },
  {
    q: 'What payment methods do you accept?',
    a: 'All major credit and debit cards via Stripe (Visa, Mastercard, American Express, Discover). More methods coming after launch.',
  },
  {
    q: 'Can I switch plans later?',
    a: 'Yes. Upgrade or downgrade anytime from your settings. Upgrades take effect immediately. Downgrades take effect immediately and end access to higher-tier features.',
  },
  {
    q: 'Is there a setup fee?',
    a: 'No setup fees, ever. The price you see is the price you pay.',
  },
  {
    q: 'What if I exceed my reply limit on Noob?',
    a: 'Noob is capped at 5 AI replies per month. You can still receive and view all reviews; AI replies pause until next month or until you upgrade.',
  },
  {
    q: 'Do you offer team accounts?',
    a: 'Yes, on GigaChad. The plan includes 1 owner + 2 member seats (3 total). Members can view reviews and draft replies but cannot access billing.',
  },
]

function FeatureCell({ value }: { value: string | boolean }) {
  if (value === true) {
    return <span className="text-[#F5B84B] text-base">✓</span>
  }
  if (value === false) {
    return <span className="text-gray-700 text-base">—</span>
  }
  return <span className="text-gray-300 text-xs sm:text-sm">{value}</span>
}

export default function PricingClient() {
  const [compareOpen, setCompareOpen] = useState(false)
  const [openFAQ, setOpenFAQ] = useState<number | null>(null)

  return (
    <>
      {/* FEATURE COMPARISON */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-10">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">
              Compare
            </p>
            <h2 className="font-serif text-3xl sm:text-4xl mb-3" style={{ background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent' }}>
              Every feature, side by side.
            </h2>
            <p className="text-gray-400 text-sm sm:text-base">
              Tap below to expand the full feature comparison.
            </p>
          </div>

          <button
            onClick={() => setCompareOpen(!compareOpen)}
            className="w-full bg-[#161616] border border-white/[0.12] rounded-2xl px-5 py-4 flex items-center justify-between hover:bg-white/[0.03] transition-colors"
          >
            <span className="text-white font-medium text-sm sm:text-base">
              {compareOpen ? 'Hide full comparison' : 'Show full comparison'}
            </span>
            <ChevronDown
              size={20}
              className={`text-gray-400 transition-transform ${compareOpen ? 'rotate-180' : ''}`}
            />
          </button>

          {compareOpen && (
            <div className="mt-6 bg-[#161616] border border-white/[0.12] rounded-2xl overflow-x-auto">
              <table className="w-full min-w-[600px]">
                <thead>
                  <tr className="border-b border-white/10">
                    <th className="text-left px-4 sm:px-6 py-4 text-xs text-gray-500 uppercase tracking-wide font-medium">
                      Feature
                    </th>
                    <th className="text-center px-3 py-4 text-xs text-gray-400 uppercase tracking-wide font-medium">
                      Noob
                    </th>
                    <th className="text-center px-3 py-4 text-xs text-[#F5B84B] uppercase tracking-wide font-medium">
                      Chad
                    </th>
                    <th className="text-center px-3 py-4 text-xs text-gray-400 uppercase tracking-wide font-medium">
                      GigaChad
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {FEATURE_CATEGORIES.map((cat, ci) => (
                    <Fragment key={cat.title}>
                      <tr className="bg-white/[0.03]">
                        <td colSpan={4} className="px-4 sm:px-6 py-3 text-xs uppercase tracking-wide text-[#F5B84B]/80 font-semibold">
                          {cat.title}
                        </td>
                      </tr>
                      {cat.rows.map((row, ri) => (
                        <tr
                          key={`${cat.title}-${row.name}`}
                          className={ri < cat.rows.length - 1 || ci < FEATURE_CATEGORIES.length - 1 ? 'border-b border-white/5' : ''}
                        >
                          <td className="px-4 sm:px-6 py-3 text-sm text-gray-300">{row.name}</td>
                          <td className="px-3 py-3 text-center"><FeatureCell value={row.noob} /></td>
                          <td className="px-3 py-3 text-center bg-[#1a1508]/40"><FeatureCell value={row.chad} /></td>
                          <td className="px-3 py-3 text-center"><FeatureCell value={row.gigachad} /></td>
                        </tr>
                      ))}
                    </Fragment>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </section>

      {/* GOLD DIVIDER */}
      <div className="max-w-5xl mx-auto px-4 sm:px-6 md:px-12">
        <div className="w-full h-px bg-gradient-to-r from-transparent via-[#F5B84B]/40 to-transparent" />
      </div>

      {/* TRUST SIGNALS */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-5xl mx-auto">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-5 flex items-start gap-3">
              <Shield size={20} className="text-[#F5B84B] flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-white text-sm font-semibold mb-1">Stripe-secured payments</p>
                <p className="text-gray-500 text-xs leading-relaxed">PCI-DSS Level 1 compliant. We never see your card.</p>
              </div>
            </div>
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-5 flex items-start gap-3">
              <Lock size={20} className="text-[#F5B84B] flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-white text-sm font-semibold mb-1">Your data stays yours</p>
                <p className="text-gray-500 text-xs leading-relaxed">
                  Export anytime. Delete anytime. See our{' '}
                  <a href="/privacy" className="text-[#F5B84B]/80 hover:text-[#F5B84B] underline underline-offset-2">privacy policy</a>.
                </p>
              </div>
            </div>
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-5 flex items-start gap-3">
              <Clock size={20} className="text-[#F5B84B] flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-white text-sm font-semibold mb-1">Cancel anytime</p>
                <p className="text-gray-500 text-xs leading-relaxed">No contracts. No retention games. Stop whenever.</p>
              </div>
            </div>
            <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-5 flex items-start gap-3">
              <Heart size={20} className="text-[#F5B84B] flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-white text-sm font-semibold mb-1">Built for the underdog</p>
                <p className="text-gray-500 text-xs leading-relaxed">By a founder who watched better businesses lose to better-reviewed ones.</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* GOLD DIVIDER */}
      <div className="max-w-5xl mx-auto px-4 sm:px-6 md:px-12">
        <div className="w-full h-px bg-gradient-to-r from-transparent via-[#F5B84B]/40 to-transparent" />
      </div>

      {/* 3-STEP SETUP GUIDE */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20 bg-[#080808]">
        <div className="max-w-4xl mx-auto">
          <div className="text-center mb-12">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">
              Get Started
            </p>
            <h2 className="font-serif text-3xl sm:text-4xl" style={{ background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent' }}>
              Up and running in 3 steps.
            </h2>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            {[
              { num: '1', title: 'Sign up in 30 seconds', body: 'Just your email and a password. No card required for Noob.' },
              { num: '2', title: 'Connect Google Business', body: 'One-click OAuth. We never store your password.' },
              { num: '3', title: 'AI drafts your replies', body: 'New reviews trigger instant drafts. You approve or edit before posting.' },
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

      {/* GOLD DIVIDER */}
      <div className="max-w-5xl mx-auto px-4 sm:px-6 md:px-12">
        <div className="w-full h-px bg-gradient-to-r from-transparent via-[#F5B84B]/40 to-transparent" />
      </div>

      {/* FAQ */}
      <section className="px-4 sm:px-6 md:px-12 py-14 sm:py-20">
        <div className="max-w-3xl mx-auto">
          <div className="text-center mb-10">
            <p className="text-xs uppercase tracking-[0.18em] text-gray-500 mb-3">
              Questions
            </p>
            <h2 className="font-serif text-3xl sm:text-4xl" style={{ background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent' }}>
              Common questions.
            </h2>
          </div>

          <div className="space-y-3">
            {FAQS.map((faq, i) => (
              <div key={i} className="bg-[#161616] border border-white/[0.12] rounded-2xl overflow-hidden">
                <button
                  onClick={() => setOpenFAQ(openFAQ === i ? null : i)}
                  className="w-full px-5 sm:px-6 py-4 flex items-center justify-between text-left hover:bg-white/[0.02] transition-colors"
                >
                  <span className="text-white text-sm sm:text-base font-medium pr-4">{faq.q}</span>
                  <ChevronDown
                    size={20}
                    className={`text-gray-400 flex-shrink-0 transition-transform ${openFAQ === i ? 'rotate-180' : ''}`}
                  />
                </button>
                {openFAQ === i && (
                  <div className="px-5 sm:px-6 pb-5 -mt-1">
                    <p className="text-gray-400 text-sm leading-relaxed">{faq.a}</p>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* GOLD DIVIDER */}
      <div className="max-w-5xl mx-auto px-4 sm:px-6 md:px-12">
        <div className="w-full h-px bg-gradient-to-r from-transparent via-[#F5B84B]/40 to-transparent" />
      </div>

      {/* FINAL CTA */}
      <section className="px-4 sm:px-6 md:px-12 py-20 sm:py-28">
        <div className="max-w-3xl mx-auto text-center">
          <h2 className="font-serif text-3xl sm:text-4xl md:text-5xl mb-5" style={{ background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent' }}>
            Ready to take control of your reviews?
          </h2>
          <p className="text-gray-400 text-base sm:text-lg mb-10">
            Join the waitlist. We launch July 23.
          </p>
          <div className="flex flex-col sm:flex-row gap-3 justify-center">
            <a
              href="/waitlist"
              className="inline-block bg-[#F5B84B] text-black rounded-full px-7 py-3.5 text-sm font-bold hover:bg-[#e5a93b] transition-colors"
            >
              Join the waitlist
            </a>
            <a
              href="#top"
              className="inline-block border border-white/20 text-white rounded-full px-7 py-3.5 text-sm font-medium hover:bg-white/5 transition-colors"
            >
              Back to plans
            </a>
          </div>
        </div>
      </section>
    </>
  )
}
