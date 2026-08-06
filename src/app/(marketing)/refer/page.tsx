import Link from 'next/link'
import Image from 'next/image'
import type { Metadata } from 'next'
import { createClient } from '@/lib/supabase/server'
import { getBusinessContext } from '@/lib/business'
import ReferralShareCard from '@/components/refer/ReferralShareCard'
import { discountPercentForReferrals } from '@/lib/referrals'

export const metadata: Metadata = {
  title: 'Refer & Save — Ominvo',
  description: 'Refer other businesses to Ominvo and save up to 10% off your subscription.',
}

const LADDER = [
  { refs: '1', discount: '5%' },
  { refs: '2', discount: '6%' },
  { refs: '3', discount: '7%' },
  { refs: '4', discount: '8%' },
  { refs: '5', discount: '9%' },
  { refs: '6+', discount: '10% (cap)' },
]

export default async function ReferPage() {
  const supabase = await createClient()
  const ctx = await getBusinessContext(supabase)

  let referralCode: string | null = null
  let successfulReferrals = 0

  if (ctx) {
    const { data: business } = await supabase
      .from('businesses')
      .select('referral_code, successful_referrals')
      .eq('id', ctx.businessId)
      .single()

    referralCode = business?.referral_code ?? null
    successfulReferrals = business?.successful_referrals ?? 0
  }

  return (
    <div className="min-h-screen bg-ominvo-black flex flex-col">
      {/* Nav */}
      <header className="flex items-center justify-between px-6 py-5 md:px-12 border-b border-white/[0.08]">
        <Link href="/">
          <Image
            src="/brand/ominvo-logo-horizontal.svg"
            alt="Ominvo"
            width={140}
            height={36}
            priority
          />
        </Link>
      </header>

      {/* Content */}
      <main className="flex-1 px-6 py-16 md:px-12">
        <div className="max-w-2xl mx-auto">
          <p className="text-xs uppercase tracking-widest text-gray-500 mb-3">Referrals</p>
          <h1 className="text-3xl font-semibold text-white mb-2">Refer & Save</h1>
          <p className="text-gray-400 text-sm leading-relaxed mb-12">
            If you send someone our way and they sign up, we cut your bill. That&apos;s it.
          </p>

          {referralCode ? (
            <div className="mb-12">
              <ReferralShareCard
                code={referralCode}
                referrals={successfulReferrals}
                discount={discountPercentForReferrals(successfulReferrals)}
              />
            </div>
          ) : (
            <div className="mb-12 rounded-2xl bg-white/5 border border-white/10 p-6">
              <h2 className="font-serif text-lg text-white mb-2">Get your share link</h2>
              <p className="text-gray-400 text-sm leading-relaxed mb-5">
                Sign in (or create an account) to get your personal referral link and start saving.
              </p>
              <div className="flex flex-wrap gap-3">
                <Link
                  href="/login"
                  className="px-5 py-2.5 rounded-full border border-white/20 text-sm font-medium text-white hover:bg-white/5 transition-colors"
                >
                  Sign in
                </Link>
                <Link
                  href="/signup"
                  className="px-5 py-2.5 rounded-full bg-[#F5B84B] text-black text-sm font-medium hover:bg-[#e5a93b] transition-colors"
                >
                  Create an account
                </Link>
              </div>
            </div>
          )}

          <div className="space-y-10">
            <section>
              <h2 className="text-base font-semibold text-white mb-3">How it works</h2>
              <ul className="space-y-1.5">
                <li className="flex gap-2 text-gray-300 text-sm leading-relaxed">
                  <span className="text-gray-600 mt-0.5 shrink-0">1</span>
                  <span>Share your link with another business owner.</span>
                </li>
                <li className="flex gap-2 text-gray-300 text-sm leading-relaxed">
                  <span className="text-gray-600 mt-0.5 shrink-0">2</span>
                  <span>They create a real Ominvo account through your link.</span>
                </li>
                <li className="flex gap-2 text-gray-300 text-sm leading-relaxed">
                  <span className="text-gray-600 mt-0.5 shrink-0">3</span>
                  <span>Your subscription discount goes up — automatically tracked, currently credited by hand.</span>
                </li>
              </ul>
            </section>

            <section>
              <h2 className="text-base font-semibold text-white mb-3">The discount ladder</h2>
              <div className="rounded-xl border border-white/10 overflow-hidden">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="bg-white/[0.03] text-gray-500 text-xs uppercase tracking-widest">
                      <th className="text-left px-4 py-2.5 font-medium">Referrals</th>
                      <th className="text-left px-4 py-2.5 font-medium">Discount</th>
                    </tr>
                  </thead>
                  <tbody>
                    {LADDER.map((row) => (
                      <tr key={row.refs} className="border-t border-white/[0.06]">
                        <td className="px-4 py-2.5 text-gray-300">{row.refs}</td>
                        <td className="px-4 py-2.5 text-gray-300">{row.discount}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>

            <section>
              <h2 className="text-base font-semibold text-white mb-3">Fine print</h2>
              <ul className="space-y-1.5">
                <li className="flex gap-2 text-gray-300 text-sm leading-relaxed">
                  <span className="text-gray-600 mt-0.5 shrink-0">—</span>
                  <span>Discounts are credited manually until Stripe live-mode is on. No cash payouts — the referral discount only reduces your own subscription.</span>
                </li>
                <li className="flex gap-2 text-gray-300 text-sm leading-relaxed">
                  <span className="text-gray-600 mt-0.5 shrink-0">—</span>
                  <span>One referral code per account.</span>
                </li>
                <li className="flex gap-2 text-gray-300 text-sm leading-relaxed">
                  <span className="text-gray-600 mt-0.5 shrink-0">—</span>
                  <span>Only counts when the referred business creates a real account — signing up with your own referral link doesn&apos;t count.</span>
                </li>
              </ul>
            </section>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-white/[0.08] px-6 py-8 md:px-12">
        <div className="max-w-2xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-gray-500">
          <Link href="/" className="hover:text-white transition-colors">
            ← Back to Ominvo
          </Link>
          <div className="flex items-center gap-5">
            <Link href="/privacy" className="hover:text-white transition-colors">
              Privacy Policy
            </Link>
            <Link href="/terms" className="hover:text-white transition-colors">
              Terms of Service
            </Link>
          </div>
        </div>
      </footer>
    </div>
  )
}
