import { Suspense } from 'react'
import { redirect } from 'next/navigation'
import Link from 'next/link'
import Image from 'next/image'
import { createClient } from '@/lib/supabase/server'
import { getBusinessContext } from '@/lib/business'
import NavLinks from '@/components/dashboard/NavLinks'
import SettingsClient from './SettingsClient'

export const metadata = { title: 'Settings — Ominvo' }

export default async function SettingsPage() {
  const supabase = await createClient()
  const {
    data: { user },
  } = await supabase.auth.getUser()

  if (!user) {
    redirect('/login?redirectTo=/settings')
  }

  const ctx = await getBusinessContext(supabase)
  if (!ctx) {
    redirect('/onboarding')
  }

  // Email preferences live on users (per-user); business info lives on businesses
  const [{ data: userProfile }, { data: businessProfile }] = await Promise.all([
    supabase
      .from('users')
      .select('email_alerts_enabled, email_alert_filter, email_digest_preference, email_digest_time, email_digest_day')
      .eq('id', user.id)
      .single(),
    supabase
      .from('businesses')
      .select('name, business_type, subscription_tier, email_monthly_report, referral_code, referred_by, successful_referrals, gbp_connected_at, gbp_location_name, gbp_refresh_token')
      .eq('id', ctx.businessId)
      .single(),
  ])

  const profile = {
    business_name: businessProfile?.name ?? '',
    business_type: businessProfile?.business_type ?? 'other',
    subscription_tier: businessProfile?.subscription_tier ?? 'noob',
    email_monthly_report: businessProfile?.email_monthly_report ?? false,
    referral_code: businessProfile?.referral_code ?? '',
    successful_referrals: businessProfile?.successful_referrals ?? 0,
    gbp_connected_at: businessProfile?.gbp_connected_at ?? null,
    gbp_location_name: businessProfile?.gbp_location_name ?? null,
    gbp_has_token: !!businessProfile?.gbp_refresh_token,
    email_alerts_enabled: userProfile?.email_alerts_enabled ?? true,
    email_alert_filter: userProfile?.email_alert_filter ?? 'all',
    email_digest_preference: userProfile?.email_digest_preference ?? 'instant',
    email_digest_time: userProfile?.email_digest_time ?? '20:00',
    email_digest_day: userProfile?.email_digest_day ?? 'monday',
  }

  const hasPassword = (user.identities ?? []).some(
    (identity) => identity.provider === 'email'
  )

  return (
    <div className="min-h-screen bg-ominvo-black flex flex-col">
      <header className="flex items-center justify-between px-6 py-5 md:px-12 border-b border-white/[0.08]">
        <div className="flex items-center gap-8">
          <Link href="/">
            <Image
              src="/brand/ominvo-logo-horizontal.svg"
              alt="Ominvo"
              width={140}
              height={36}
              priority
            />
          </Link>
          <NavLinks />
        </div>
        <div className="flex items-center gap-4">
          <span className="text-gray-400 text-sm">{user.email}</span>
          <form action="/api/auth/logout" method="post">
            <button
              type="submit"
              className="text-sm border border-white/20 rounded-lg px-4 py-2 text-white hover:bg-white/5 transition-colors"
            >
              Logout
            </button>
          </form>
        </div>
      </header>

      {/* Mobile bottom nav */}
      <nav className="md:hidden fixed bottom-0 left-0 right-0 z-40 bg-[#0A0A0A] border-t border-white/[0.08] flex items-center justify-around px-2 py-2">
        <Link href="/dashboard" className="flex flex-col items-center gap-1 px-4 py-1.5 text-gray-500 hover:text-white transition-colors">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
            <rect x="3" y="3" width="7" height="7" rx="1" />
            <rect x="14" y="3" width="7" height="7" rx="1" />
            <rect x="3" y="14" width="7" height="7" rx="1" />
            <rect x="14" y="14" width="7" height="7" rx="1" />
          </svg>
          <span className="text-[10px] font-medium">Dashboard</span>
        </Link>
        <Link href="/reviews" className="flex flex-col items-center gap-1 px-4 py-1.5 text-gray-500 hover:text-white transition-colors">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
            <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" />
          </svg>
          <span className="text-[10px] font-medium">Reviews</span>
        </Link>
        <Link href="/settings" className="flex flex-col items-center gap-1 px-4 py-1.5 text-white transition-colors">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
            <circle cx="12" cy="12" r="3" />
            <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z" />
          </svg>
          <span className="text-[10px] font-medium">Settings</span>
        </Link>
      </nav>

      <main className="flex-1 px-6 py-10 md:px-12 pb-24 md:pb-10">
        <div className="max-w-2xl mx-auto">
          <div className="mb-10">
            <h1 className="font-serif text-[2rem] font-semibold text-white leading-tight">
              Settings
            </h1>
            <p className="text-gray-400 text-sm mt-1.5">
              Manage your account and preferences
            </p>
          </div>
          <Suspense>
            <SettingsClient
              userId={user.id}
              businessId={ctx.businessId}
              email={user.email ?? ''}
              hasPassword={hasPassword}
              businessName={profile.business_name as string}
              businessType={profile.business_type as string}
              subscriptionTier={profile.subscription_tier as string}
              emailMonthlyReport={profile.email_monthly_report as boolean}
              referralCode={profile.referral_code as string}
              successfulReferrals={profile.successful_referrals as number}
              gbpConnectedAt={profile.gbp_connected_at as string | null}
              gbpLocationName={profile.gbp_location_name as string | null}
              gbpHasToken={profile.gbp_has_token}
              emailAlertsEnabled={profile.email_alerts_enabled as boolean}
              emailAlertFilter={profile.email_alert_filter as string}
              emailDigestPreference={profile.email_digest_preference as string}
              emailDigestTime={profile.email_digest_time as string}
              emailDigestDay={profile.email_digest_day as string}
              role={ctx.role}
            />
          </Suspense>
        </div>
      </main>
    </div>
  )
}
