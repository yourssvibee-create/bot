import { redirect } from 'next/navigation'
import Link from 'next/link'
import Image from 'next/image'
import { createClient } from '@/lib/supabase/server'
import NavLinks from '@/components/dashboard/NavLinks'
import EmailAlertCard from '@/components/dashboard/EmailAlertCard'

export const metadata = { title: 'Dashboard — Ominvo' }

export default async function DashboardPage() {
  const supabase = await createClient()
  const {
    data: { user },
  } = await supabase.auth.getUser()

  if (!user) {
    redirect('/login')
  }

  const { data: profile } = await supabase
    .from('users')
    .select('business_name')
    .eq('id', user.id)
    .single()

  const displayName = profile?.business_name ?? user.email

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

      <main className="flex flex-1 flex-col items-center justify-center px-6 py-24 text-center">
        <div>
          <h1 className="font-serif text-4xl md:text-5xl font-semibold text-white mb-4">
            Welcome, {displayName}
          </h1>
          <p className="text-gray-400 text-lg max-w-sm mx-auto">
            This is your dashboard. We&apos;ll build the real thing on Day 6–7.
          </p>
        </div>
        <EmailAlertCard />
      </main>
    </div>
  )
}
