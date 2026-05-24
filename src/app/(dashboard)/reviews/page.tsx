import { redirect } from 'next/navigation'
import Link from 'next/link'
import Image from 'next/image'
import { createClient } from '@/lib/supabase/server'
import ReviewsClient from './ReviewsClient'

export const metadata = { title: 'Reviews — Ominvo' }

export default async function ReviewsPage() {
  const supabase = await createClient()
  const {
    data: { user },
  } = await supabase.auth.getUser()

  if (!user) {
    redirect('/login')
  }

  const { data: userRow } = await supabase
    .from('users')
    .select('subscription_tier')
    .eq('id', user.id)
    .single()

  const subscriptionTier = (userRow?.subscription_tier as string) ?? 'noob'

  let aiRepliesUsed = 0
  if (subscriptionTier === 'noob') {
    const now = new Date()
    const monthStart = new Date(now.getFullYear(), now.getMonth(), 1).toISOString()
    const { count } = await supabase
      .from('ai_responses')
      .select('id', { count: 'exact', head: true })
      .eq('user_id', user.id)
      .gte('created_at', monthStart)
    aiRepliesUsed = count ?? 0
  }

  const { count: totalPostedReplies } = await supabase
    .from('ai_responses')
    .select('id', { count: 'exact', head: true })
    .eq('user_id', user.id)
    .eq('status', 'posted')

  return (
    <div className="min-h-screen bg-ominvo-black flex flex-col">

      {/* ── Top nav ─────────────────────────────────────────── */}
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
          <nav className="hidden md:flex items-center gap-5">
            <Link
              href="/dashboard"
              className="text-gray-400 text-sm hover:text-white transition-colors"
            >
              Dashboard
            </Link>
            <span className="text-white text-sm font-medium">Reviews</span>
          </nav>
        </div>
        <form action="/api/auth/logout" method="post">
          <button
            type="submit"
            className="text-sm border border-white/20 rounded-lg px-4 py-2 text-white hover:bg-white/5 transition-colors"
          >
            Logout
          </button>
        </form>
      </header>

      {/* ── Main content ────────────────────────────────────── */}
      <main className="flex-1 px-6 py-10 md:px-12">
        <div className="max-w-4xl mx-auto">

          {/* Page header */}
          <div className="flex items-start justify-between gap-4 mb-10">
            <div>
              <h1 className="font-serif text-[2rem] font-semibold text-white leading-tight">
                Reviews
              </h1>
              <p className="text-gray-400 text-sm mt-1.5">
                Manage and respond to your customer reviews
              </p>
            </div>

            {/* Connect button — disabled with tooltip */}
            <div className="relative group flex-shrink-0">
              <button
                disabled
                className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/[0.03] px-5 py-2.5 text-sm text-gray-500 cursor-not-allowed select-none"
              >
                <svg
                  width="13"
                  height="13"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                >
                  <rect x="3" y="11" width="18" height="11" rx="2" ry="2" />
                  <path d="M7 11V7a5 5 0 0 1 10 0v4" />
                </svg>
                Connect Google Business
              </button>
              {/* Tooltip */}
              <div className="pointer-events-none absolute right-0 top-full mt-2 z-20 opacity-0 group-hover:opacity-100 transition-opacity duration-150">
                <div className="rounded-lg border border-white/10 bg-white/10 px-3 py-2 text-xs text-gray-300 whitespace-nowrap backdrop-blur-sm">
                  Available after GBP verification
                </div>
              </div>
            </div>
          </div>

          <ReviewsClient
            subscriptionTier={subscriptionTier}
            aiRepliesUsed={aiRepliesUsed}
            totalPostedReplies={totalPostedReplies ?? 0}
          />

        </div>
      </main>

    </div>
  )
}
