import { redirect } from 'next/navigation'
import Link from 'next/link'
import Image from 'next/image'
import { createClient, createServiceClient } from '@/lib/supabase/server'
import { getBusinessContext } from '@/lib/business'
import NavLinks from '@/components/dashboard/NavLinks'
import DashboardClient from '@/components/dashboard/DashboardClient'
import ActivityPing from '@/components/dashboard/ActivityPing'
import type { Review } from '@/types/reviews'

export const metadata = { title: 'Dashboard — Ominvo' }

export default async function DashboardPage() {
  const supabase = await createClient()
  const {
    data: { user },
  } = await supabase.auth.getUser()

  if (!user) {
    redirect('/login?redirectTo=/dashboard')
  }

  const ctx = await getBusinessContext(supabase)
  if (!ctx) {
    if (user.email) {
      const serviceClient = createServiceClient()
      const { data: pendingInvite } = await serviceClient
        .from('team_invites')
        .select('token')
        .eq('email', user.email.toLowerCase())
        .eq('status', 'pending')
        .gt('expires_at', new Date().toISOString())
        .limit(1)
        .single()
      if (pendingInvite?.token) {
        redirect(`/accept-invite?token=${pendingInvite.token}`)
      }
    }
    redirect('/onboarding')
  }

  const { count: totalPostedReplies } = await supabase
    .from('ai_responses')
    .select('id', { count: 'exact', head: true })
    .eq('business_id', ctx.businessId)
    .eq('status', 'posted')

  const { data: businessRow } = await supabase
    .from('businesses')
    .select('subscription_tier')
    .eq('id', ctx.businessId)
    .single()

  const subscriptionTier = businessRow?.subscription_tier ?? 'noob'

  const { data: reviewRows } = await supabase
    .from('reviews')
    .select('id, reviewer_name, rating, review_text, review_date, is_replied')
    .eq('business_id', ctx.businessId)
    .order('review_date', { ascending: false })

  const reviews: Review[] = (reviewRows ?? []).map((r) => ({
    id: r.id,
    name: r.reviewer_name,
    rating: r.rating,
    text: r.review_text ?? '',
    createdAt: new Date(r.review_date),
    replied: r.is_replied,
  }))

  const now = new Date()

  const serviceClientForTiming = createServiceClient()
  const { data: timingRow } = await serviceClientForTiming
    .from('review_timing_snapshots')
    .select('peak_review_hour, avg_response_hours, sample_size')
    .eq('business_id', ctx.businessId)
    .order('week_ending', { ascending: false })
    .limit(1)
    .maybeSingle()

  const timingSnapshot = timingRow
    ? {
        peakReviewHour: timingRow.peak_review_hour as number | null,
        avgResponseHours: timingRow.avg_response_hours as number | null,
        sampleSize: timingRow.sample_size as number,
      }
    : null

  return (
    <div className="min-h-screen bg-ominvo-black flex flex-col">
      <ActivityPing />

      {/* Top nav */}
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
          <span className="text-gray-400 text-sm hidden md:block">{user.email}</span>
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
        <Link href="/dashboard" className="flex flex-col items-center gap-1 px-4 py-1.5 text-white transition-colors">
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
        <Link href="/settings" className="flex flex-col items-center gap-1 px-4 py-1.5 text-gray-500 hover:text-white transition-colors">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
            <circle cx="12" cy="12" r="3" />
            <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z" />
          </svg>
          <span className="text-[10px] font-medium">Settings</span>
        </Link>
      </nav>

      {/* Main content */}
      <main className="flex-1 px-6 py-10 md:px-12 pb-24 md:pb-10">
        <div className="max-w-4xl mx-auto">

          <div className="mb-10">
            <h1 className="font-serif text-[2rem] font-semibold text-white leading-tight">Dashboard</h1>
            <p className="text-gray-400 text-sm mt-1.5">Your business performance at a glance</p>
          </div>

          <DashboardClient totalPostedReplies={totalPostedReplies ?? 0} subscriptionTier={subscriptionTier} reviews={reviews} now={now} timingSnapshot={timingSnapshot} />

        </div>
      </main>

    </div>
  )
}
