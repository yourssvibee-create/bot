import Link from 'next/link'
import Image from 'next/image'
import { redirect } from 'next/navigation'
import AuthSunEffect from '@/components/home/AuthSunEffect'
import CheckEmailClient from './CheckEmailClient'
import { isSafeRedirect } from '@/lib/safe-redirect'
import { createServiceClient } from '@/lib/supabase/server'

export const metadata = { title: 'Check your email — Ominvo' }

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

export default async function CheckEmailPage({
  searchParams,
}: {
  searchParams: Promise<{ [key: string]: string | string[] | undefined }>
}) {
  const params = await searchParams
  const raw = Array.isArray(params.email) ? params.email[0] : params.email

  if (!raw || !EMAIL_RE.test(raw)) {
    redirect('/signup')
  }

  const email = raw
  const rawRedirect = Array.isArray(params.redirectTo) ? params.redirectTo[0] : params.redirectTo
  const redirectTo = isSafeRedirect(rawRedirect ?? null) ?? undefined

  const rawUid = Array.isArray(params.uid) ? params.uid[0] : params.uid
  let referralCode: string | null = null
  const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i
  if (rawUid && typeof rawUid === 'string' && UUID_RE.test(rawUid)) {
    try {
      const svc = createServiceClient()
      const { data: membership } = await svc
        .from('business_members')
        .select('business_id')
        .eq('user_id', rawUid)
        .eq('role', 'owner')
        .maybeSingle()
      if (membership?.business_id) {
        const { data: business } = await svc
          .from('businesses')
          .select('referral_code')
          .eq('id', membership.business_id)
          .maybeSingle()
        if (business?.referral_code) {
          referralCode = business.referral_code
        }
      }
    } catch {
      // Silent — /check-email must never crash on the lookup path
    }
  }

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
          Already verified?{' '}
          <Link href="/login" className="text-white hover:underline">
            Sign in
          </Link>
        </span>
      </header>

      {/* Centered card */}
      <div className="relative z-10 flex flex-1 items-center justify-center px-6 py-12">
        <CheckEmailClient email={email} redirectTo={redirectTo} referralCode={referralCode} />
      </div>
    </div>
  )
}
