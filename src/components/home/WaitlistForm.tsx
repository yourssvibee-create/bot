'use client'

import { useState, useEffect } from 'react'
import { CheckCircle2, Clock, Copy, Check } from 'lucide-react'
import SunEffect from '@/components/home/SunEffect'
import CountryCounter from '@/components/waitlist/CountryCounter'
import Leaderboard from '@/components/waitlist/Leaderboard'
import HeroVideo from '@/components/waitlist/HeroVideo'

type FormState = 'idle' | 'loading' | 'success_beta' | 'success_launch' | 'already_registered' | 'error'
type CountryCode = 'US' | 'CA' | 'UK' | 'AU' | 'other'

type SuccessData = {
  cohort: 'beta' | 'launch'
  position: number
  referralCode: string
}

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
const REF_RE = /^[0-9A-F]{8}$/i

const TWEMOJI_BASE = 'https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/svg'

const COUNTRIES: { code: CountryCode; flagSrc: string; label: string }[] = [
  { code: 'US', flagSrc: `${TWEMOJI_BASE}/1f1fa-1f1f8.svg`, label: 'United States' },
  { code: 'CA', flagSrc: `${TWEMOJI_BASE}/1f1e8-1f1e6.svg`, label: 'Canada' },
  { code: 'UK', flagSrc: `${TWEMOJI_BASE}/1f1ec-1f1e7.svg`, label: 'United Kingdom' },
  { code: 'AU', flagSrc: `${TWEMOJI_BASE}/1f1e6-1f1fa.svg`, label: 'Australia' },
  { code: 'other', flagSrc: `${TWEMOJI_BASE}/1f30d.svg`, label: 'Other' },
]

export default function WaitlistForm() {
  const [formState, setFormState] = useState<FormState>('idle')
  const [email, setEmail] = useState('')
  const [name, setName] = useState('')
  const [country, setCountry] = useState<CountryCode | ''>('')
  const [countryOther, setCountryOther] = useState('')
  const [errorMessage, setErrorMessage] = useState('')
  const [successData, setSuccessData] = useState<SuccessData | null>(null)
  const [ref, setRef] = useState<string | null>(null)
  const [countryDropdownOpen, setCountryDropdownOpen] = useState(false)
  const [copied, setCopied] = useState(false)

  useEffect(() => {
    const params = new URLSearchParams(window.location.search)
    const rawRef = params.get('ref')
    if (rawRef && REF_RE.test(rawRef)) {
      setRef(rawRef.toUpperCase())
    }
  }, [])

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    setErrorMessage('')

    if (!EMAIL_RE.test(email.trim())) {
      setErrorMessage('Please enter a valid email address.')
      setFormState('error')
      return
    }
    if (!name.trim()) {
      setErrorMessage('Please enter your name.')
      setFormState('error')
      return
    }
    if (!country) {
      setErrorMessage('Please select your country.')
      setFormState('error')
      return
    }
    if (country === 'other' && !countryOther.trim()) {
      setErrorMessage('Please tell us which country.')
      setFormState('error')
      return
    }
    if (country === 'other' && countryOther.trim().length > 100) {
      setErrorMessage('Country name is too long.')
      setFormState('error')
      return
    }

    setFormState('loading')

    try {
      const res = await fetch('/api/waitlist', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email: email.trim(),
          name: name.trim(),
          country,
          country_other: country === 'other' ? countryOther.trim() : undefined,
          ref: ref ?? undefined,
        }),
      })

      const data = await res.json()

      if (res.ok && data.status === 'success' && data.cohort === 'beta') {
        setSuccessData({ cohort: data.cohort, position: data.position, referralCode: data.referralCode })
        setFormState('success_beta')
      } else if (res.ok && data.status === 'success' && data.cohort === 'launch') {
        setSuccessData({ cohort: data.cohort, position: data.position, referralCode: data.referralCode })
        setFormState('success_launch')
      } else if (data.status === 'already_registered') {
        setSuccessData({ cohort: data.cohort, position: data.position, referralCode: data.referralCode })
        setFormState('already_registered')
      } else if (res.status >= 400 && res.status < 500) {
        setErrorMessage(data.error || 'Something went wrong. Please try again.')
        setFormState('error')
      } else {
        setErrorMessage('Something went wrong. Please try again.')
        setFormState('error')
      }
    } catch {
      setErrorMessage('Something went wrong. Please try again.')
      setFormState('error')
    }
  }

  const copyLink = () => {
    if (!successData) return
    navigator.clipboard.writeText(`https://ominvo.com/waitlist?ref=${successData.referralCode}`)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <main className="relative min-h-screen bg-ominvo-black text-white overflow-x-hidden">
      <div className="relative z-10">
        {/* Section 1 — Minimal logo header */}
        <header className="px-6 py-6 md:px-10 md:py-8">
          <div className="flex items-center gap-2">
            <div className="w-6 h-6 rounded-full border-2 border-white flex items-center justify-center">
              <div className="w-2 h-2 rounded-full bg-[#F5B84B]" />
            </div>
            <span className="font-serif text-xl">ominvo</span>
          </div>
        </header>

        {/* Section 2 — Hero + form, or success state */}
        {(formState === 'idle' || formState === 'loading' || formState === 'error') && (
          <section className="relative overflow-hidden">
            <div className="absolute inset-0 pointer-events-none">
              <SunEffect />
            </div>
            <div className="relative z-10 px-4 pt-4 pb-16 md:pb-24">
              <div className="max-w-lg mx-auto">
                <div className="bg-white/[0.06] border border-white/10 rounded-2xl p-6 md:p-8 backdrop-blur-sm">
                  <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/30 mb-6">
                    <span className="text-xs uppercase tracking-widest text-[#F5B84B] font-medium">
                      Private Beta · July 23
                    </span>
                  </div>

                  <h1
                    className="font-serif text-3xl md:text-4xl font-normal leading-tight tracking-tight mb-4"
                    style={{ background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent' }}
                  >
                    Google reviews, answered in your voice.
                  </h1>

                  <p className="text-gray-400 text-sm md:text-base leading-relaxed mb-8">
                    AI drafts every reply in seconds. You approve. It posts. Lock in $30/month for life — 20 spots for the private beta.
                  </p>

                  <div className="mb-8">
                    <HeroVideo />
                  </div>

                  <form onSubmit={handleSubmit} className="space-y-4">
                    <div>
                      <label htmlFor="email" className="block text-sm text-gray-300 mb-2">Email address</label>
                      <input
                        id="email"
                        type="email"
                        required
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        placeholder="your@email.com"
                        className="w-full px-4 py-3 rounded-lg bg-white/[0.04] border border-white/10 text-white placeholder:text-gray-500 focus:outline-none focus:border-[#F5B84B]/50 transition-colors"
                      />
                    </div>

                    <div>
                      <label htmlFor="name" className="block text-sm text-gray-300 mb-2">Your name</label>
                      <input
                        id="name"
                        type="text"
                        required
                        value={name}
                        onChange={(e) => setName(e.target.value)}
                        placeholder="Maria"
                        className="w-full px-4 py-3 rounded-lg bg-white/[0.04] border border-white/10 text-white placeholder:text-gray-500 focus:outline-none focus:border-[#F5B84B]/50 transition-colors"
                      />
                    </div>

                    <div>
                      <label className="block text-sm text-gray-300 mb-2">Country</label>
                      <div className="relative">
                        <button
                          type="button"
                          onClick={() => setCountryDropdownOpen(!countryDropdownOpen)}
                          className="w-full px-4 py-3 rounded-lg bg-white/[0.04] border border-white/10 text-white text-left flex items-center justify-between focus:outline-none focus:border-[#F5B84B]/50 transition-colors"
                        >
                          {country ? (
                            <span className="flex items-center gap-2">
                              <img src={COUNTRIES.find((c) => c.code === country)?.flagSrc} alt="" width={20} height={20} className="w-5 h-5 flex-shrink-0" />
                              <span>{COUNTRIES.find((c) => c.code === country)?.label}</span>
                            </span>
                          ) : (
                            <span className="text-gray-500">Where are you based?</span>
                          )}
                          <svg className={`w-4 h-4 transition-transform ${countryDropdownOpen ? 'rotate-180' : ''}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                          </svg>
                        </button>
                        {countryDropdownOpen && (
                          <div className="absolute z-20 top-full mt-2 w-full rounded-lg bg-[#141414] border border-white/10 overflow-hidden shadow-2xl">
                            {COUNTRIES.map((c) => (
                              <button
                                key={c.code}
                                type="button"
                                onClick={() => { setCountry(c.code); setCountryDropdownOpen(false) }}
                                className="w-full px-4 py-3 flex items-center gap-2 text-left hover:bg-white/[0.06] transition-colors"
                              >
                                <img src={c.flagSrc} alt="" width={20} height={20} loading="lazy" className="w-5 h-5 flex-shrink-0" />
                                <span>{c.label}</span>
                              </button>
                            ))}
                          </div>
                        )}
                      </div>
                    </div>

                    {country === 'other' && (
                      <div>
                        <label htmlFor="countryOther" className="block text-sm text-gray-300 mb-2">Which country?</label>
                        <input
                          id="countryOther"
                          type="text"
                          required
                          maxLength={100}
                          value={countryOther}
                          onChange={(e) => setCountryOther(e.target.value)}
                          placeholder="e.g. Germany"
                          className="w-full px-4 py-3 rounded-lg bg-white/[0.04] border border-white/10 text-white placeholder:text-gray-500 focus:outline-none focus:border-[#F5B84B]/50 transition-colors"
                        />
                      </div>
                    )}

                    <button
                      type="submit"
                      disabled={formState === 'loading'}
                      className="w-full px-6 py-4 rounded-lg bg-white text-black font-medium text-base hover:bg-[#F5B84B] transition-colors disabled:opacity-60 disabled:cursor-not-allowed"
                    >
                      {formState === 'loading' ? 'Claiming your spot...' : 'Claim Your Spot'}
                    </button>

                    <p className="text-xs text-gray-500 text-center leading-relaxed pt-2">
                      No credit card. No spam. Cancel anytime.<br />
                      Beta open in US, Canada, UK, and Australia.
                    </p>

                    {formState === 'error' && (
                      <p className="text-sm text-red-400 text-center">{errorMessage}</p>
                    )}
                  </form>
                </div>
              </div>
            </div>
          </section>
        )}

        {(formState === 'success_beta' || formState === 'success_launch' || formState === 'already_registered') && (
          <section className="relative overflow-hidden">
            <div className="absolute inset-0 pointer-events-none">
              <SunEffect />
            </div>
            <div className="relative z-10 px-4 pt-4 pb-16 md:pb-24">
              <div className="max-w-lg mx-auto">
                <div className="bg-white/[0.06] border border-white/10 rounded-2xl p-6 md:p-8 backdrop-blur-sm">
                  <div className="mb-6 flex justify-center">
                    {formState === 'success_launch' ? (
                      <div className="w-16 h-16 rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/30 flex items-center justify-center">
                        <Clock className="w-8 h-8 text-[#F5B84B]" />
                      </div>
                    ) : (
                      <div className="w-16 h-16 rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/30 flex items-center justify-center">
                        <CheckCircle2 className="w-8 h-8 text-[#F5B84B]" />
                      </div>
                    )}
                  </div>

                  <h1
                    className="font-serif text-2xl md:text-3xl font-normal leading-tight tracking-tight mb-4 text-center"
                    style={{ background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent' }}
                  >
                    {formState === 'success_beta' && successData && (
                      <>You&apos;re #{successData.position}. You&apos;re in the beta.</>
                    )}
                    {formState === 'success_launch' && successData && (
                      <>You&apos;re #{successData.position} on the launch list.</>
                    )}
                    {formState === 'already_registered' && (
                      <>You&apos;re already on the list.</>
                    )}
                  </h1>

                  <p className="text-gray-400 text-base leading-relaxed mb-8 text-center">
                    {formState === 'success_beta' && "July 23. First 20 people. Locked at $30/month for life."}
                    {formState === 'success_launch' && country === 'other' && "The private beta is US, Canada, UK, and Australia only. You'll get first access when we open publicly, with the $30/month price still locked for you."}
                    {formState === 'success_launch' && country !== 'other' && "The 20 beta spots filled, but you're first in line when we open publicly. Same $30/month lock-in for launch-list signups."}
                    {formState === 'already_registered' && successData && `You joined earlier. We'll email you before July 23 with your setup link. Your position: #${successData.position}.`}
                  </p>

                  <p className="text-gray-400 text-sm leading-relaxed mb-10 text-center">
                    Check your inbox — confirmation email coming in the next 5 minutes. If it&apos;s not there, check spam or email <a href="mailto:hello@ominvo.com" className="text-[#F5B84B] hover:underline">hello@ominvo.com</a>.
                  </p>

                  {successData && successData.referralCode && (
                    <div className="rounded-2xl bg-white/[0.04] border border-[#F5B84B]/20 p-6">
                      <h2 className="font-serif text-lg text-[#F5B84B] mb-3">
                        Share this with someone building the same thing.
                      </h2>
                      <p className="text-gray-400 text-sm leading-relaxed mb-5">
                        If they join through your link, I&apos;ll credit you one free month when we launch. No cap. This is how solo founders grow — one honest recommendation at a time.
                      </p>

                      <div className="rounded-lg bg-black/40 border border-white/10 p-4 mb-4">
                        <p className="text-xs text-gray-500 uppercase tracking-widest mb-2">Your link</p>
                        <div className="flex items-center gap-2">
                          <code className="text-[#F5B84B] text-sm font-mono break-all flex-1">
                            ominvo.com/waitlist?ref={successData.referralCode}
                          </code>
                          <button
                            type="button"
                            onClick={copyLink}
                            className="shrink-0 px-3 py-1.5 rounded-md bg-white/10 hover:bg-white/20 transition-colors text-xs flex items-center gap-1"
                          >
                            {copied ? <><Check className="w-3 h-3" /> Copied</> : <><Copy className="w-3 h-3" /> Copy</>}
                          </button>
                        </div>
                      </div>

                      <div className="grid grid-cols-4 gap-2">
                        <a
                          href={`https://twitter.com/intent/tweet?text=${encodeURIComponent('Just joined the Ominvo private beta — AI-drafted replies for Google reviews. Locking in $30/mo for life:')}&url=${encodeURIComponent(`https://ominvo.com/waitlist?ref=${successData.referralCode}`)}`}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="px-3 py-2 rounded-md border border-white/10 hover:border-[#F5B84B]/50 text-xs text-center transition-colors"
                        >
                          X
                        </a>
                        <a
                          href={`https://www.linkedin.com/sharing/share-offsite/?url=${encodeURIComponent(`https://ominvo.com/waitlist?ref=${successData.referralCode}`)}`}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="px-3 py-2 rounded-md border border-white/10 hover:border-[#F5B84B]/50 text-xs text-center transition-colors"
                        >
                          LinkedIn
                        </a>
                        <a
                          href={`https://wa.me/?text=${encodeURIComponent(`Just joined the Ominvo private beta — AI-drafted replies for Google reviews. Locking in $30/mo for life: https://ominvo.com/waitlist?ref=${successData.referralCode}`)}`}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="px-3 py-2 rounded-md border border-white/10 hover:border-[#F5B84B]/50 text-xs text-center transition-colors"
                        >
                          WhatsApp
                        </a>
                        <button
                          type="button"
                          onClick={copyLink}
                          className="px-3 py-2 rounded-md border border-white/10 hover:border-[#F5B84B]/50 text-xs text-center transition-colors"
                        >
                          Copy
                        </button>
                      </div>
                    </div>
                  )}
                </div>

                <div className="mt-4">
                  <Leaderboard />
                </div>
              </div>
            </div>
          </section>
        )}

        {/* Section 3 — Country counter, rendered on all states */}
        <CountryCounter />

        {/* Section 3b — Leaderboard, pre-signup states only (success view already has its own copy above) */}
        {(formState === 'idle' || formState === 'loading' || formState === 'error') && (
          <div className="max-w-4xl mx-auto px-6 -mt-8 pb-8">
            <details className="max-w-sm mx-auto group">
              <summary className="cursor-pointer text-center text-xs uppercase tracking-widest text-gray-500 hover:text-gray-300 transition-colors list-none">
                See top referrers
              </summary>
              <div className="mt-4">
                <Leaderboard />
              </div>
            </details>
          </div>
        )}

        {/* Section 4 — Stat strip */}
        <section className="max-w-4xl mx-auto px-6 py-16 border-t border-white/5">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 md:gap-12">
            <div>
              <p className="font-serif text-4xl md:text-5xl text-[#F5B84B] mb-2">97%</p>
              <p className="text-gray-400 text-sm leading-relaxed">of customers read reviews before visiting a local business</p>
              <p className="text-gray-600 text-xs mt-2">BrightLocal, 2024</p>
            </div>
            <div>
              <p className="font-serif text-4xl md:text-5xl text-[#F5B84B] mb-2">63%</p>
              <p className="text-gray-400 text-sm leading-relaxed">of 1-3 star reviews never get a reply from the owner</p>
              <p className="text-gray-600 text-xs mt-2">ReviewTrackers, 2024</p>
            </div>
            <div>
              <p className="font-serif text-4xl md:text-5xl text-[#F5B84B] mb-2">41%</p>
              <p className="text-gray-400 text-sm leading-relaxed">more likely to return if the owner responds to their review</p>
              <p className="text-gray-600 text-xs mt-2">Harvard Business Review</p>
            </div>
          </div>
        </section>

        {/* Section 5 — Founder note */}
        <section className="max-w-2xl mx-auto px-6 py-16 border-t border-white/5">
          <h2 className="font-serif text-2xl md:text-3xl mb-6">
            I&apos;m building this solo. Here&apos;s what you get.
          </h2>
          <div className="space-y-4 text-gray-400 text-base leading-relaxed">
            <p>
              I&apos;m Nishant. I&apos;ve been building Ominvo alone for 81 days. On July 23, the first 20 people on this list get the full product at $30/month locked in for life — while everyone else pays the regular price after launch.
            </p>
            <p>
              You also get a direct line to me. Every feature request you send goes into my inbox. Every bug you find gets a response from the person who wrote the code. That&apos;s the trade — you&apos;re early, so you shape what this becomes.
            </p>
            <p>
              No fake urgency. If the 20 spots aren&apos;t full by July 23, they stay $30 for whoever&apos;s on the list. If they fill early, we open a launch list at standard pricing. Either way, you get in first.
            </p>
          </div>
        </section>

        {/* Section 6 — FAQ */}
        <section className="max-w-2xl mx-auto px-6 py-16 border-t border-white/5">
          <h2 className="font-serif text-2xl md:text-3xl mb-8">
            Common questions.
          </h2>
          <div className="space-y-4">
            <details open className="group border border-white/10 rounded-lg overflow-hidden">
              <summary className="cursor-pointer px-5 py-4 flex items-center justify-between hover:bg-white/[0.02] transition-colors">
                <span className="font-medium">When exactly do I get access?</span>
                <svg className="w-4 h-4 text-gray-500 group-open:rotate-180 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" /></svg>
              </summary>
              <div className="px-5 pb-4 text-gray-400 text-sm leading-relaxed">
                July 23, 2026. You&apos;ll get a setup email that morning with your login link and a 10-minute walkthrough video.
              </div>
            </details>
            <details className="group border border-white/10 rounded-lg overflow-hidden">
              <summary className="cursor-pointer px-5 py-4 flex items-center justify-between hover:bg-white/[0.02] transition-colors">
                <span className="font-medium">Do I need a Google Business Profile?</span>
                <svg className="w-4 h-4 text-gray-500 group-open:rotate-180 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" /></svg>
              </summary>
              <div className="px-5 pb-4 text-gray-400 text-sm leading-relaxed">
                Yes. Ominvo connects to your GBP through Google&apos;s official OAuth. Your Google credentials never touch our servers — that&apos;s how the OAuth spec works, and it&apos;s why Google requires it.
              </div>
            </details>
            <details className="group border border-white/10 rounded-lg overflow-hidden">
              <summary className="cursor-pointer px-5 py-4 flex items-center justify-between hover:bg-white/[0.02] transition-colors">
                <span className="font-medium">What if I don&apos;t like it?</span>
                <svg className="w-4 h-4 text-gray-500 group-open:rotate-180 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" /></svg>
              </summary>
              <div className="px-5 pb-4 text-gray-400 text-sm leading-relaxed">
                Cancel anytime from your account. Month-to-month, no contracts. If you cancel in the first 30 days, I&apos;ll ask you why over email — that&apos;s the only follow-up you&apos;ll get.
              </div>
            </details>
          </div>
        </section>
      </div>
    </main>
  )
}
