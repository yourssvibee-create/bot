import { Suspense } from 'react'
import { redirect } from 'next/navigation'
import Link from 'next/link'
import Image from 'next/image'
import { createClient } from '@/lib/supabase/server'
import NavLinks from '@/components/dashboard/NavLinks'
import SettingsClient from './SettingsClient'

export const metadata = { title: 'Settings — Ominvo' }

export default async function SettingsPage() {
  const supabase = await createClient()
  const {
    data: { user },
  } = await supabase.auth.getUser()

  if (!user) {
    redirect('/login')
  }

  const { data: profile } = await supabase
    .from('users')
    .select('id, business_name, business_type, subscription_tier, email_alerts_enabled')
    .eq('id', user.id)
    .single()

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

      <main className="flex-1 px-6 py-10 md:px-12">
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
              email={user.email ?? ''}
              hasPassword={hasPassword}
              businessName={(profile?.business_name as string) ?? ''}
              businessType={(profile?.business_type as string) ?? 'other'}
              subscriptionTier={(profile?.subscription_tier as string) ?? 'noob'}
              emailAlertsEnabled={(profile?.email_alerts_enabled as boolean) ?? true}
            />
          </Suspense>
        </div>
      </main>
    </div>
  )
}
