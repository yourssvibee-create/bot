import Link from 'next/link'
import Image from 'next/image'
import SignupForm from './SignupForm'
import AuthSunEffect from '@/components/home/AuthSunEffect'
import { isSafeRedirect } from '@/lib/safe-redirect'
import { normalizeReferralCode } from '@/lib/referrals'

export const metadata = { title: 'Create account — Ominvo' }

export default async function SignupPage({
  searchParams,
}: {
  searchParams: Promise<{ redirectTo?: string; ref?: string }>
}) {
  const params = await searchParams
  const redirectTo = isSafeRedirect(params.redirectTo) ?? undefined
  const referredBy = normalizeReferralCode(params.ref) ?? undefined

  return (
    <div className="min-h-screen bg-ominvo-black flex flex-col relative overflow-hidden">
      <AuthSunEffect />

      {/* Nav */}
      <header className="relative z-10 flex items-center justify-between px-6 py-5 md:px-12">
        <Link href="/">
          <Image
            src="/brand/ominvo-logo-horizontal.svg"
            alt="Ominvo"
            width={140}
            height={36}
            priority
          />
        </Link>
        <span className="text-gray-400 text-sm">
          Already have an account?{' '}
          <Link href={redirectTo ? `/login?redirectTo=${encodeURIComponent(redirectTo)}` : '/login'} className="text-white hover:underline">
            Sign in
          </Link>
        </span>
      </header>

      {/* Centered card */}
      <div className="relative z-10 flex flex-1 items-center justify-center px-6 py-12">
        <SignupForm redirectTo={redirectTo} referredBy={referredBy} />
      </div>
    </div>
  )
}
