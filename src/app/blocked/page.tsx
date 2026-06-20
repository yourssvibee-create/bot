import { createClient } from '@/lib/supabase/server'
import { createServiceClient } from '@/lib/supabase/server'
import { redirect } from 'next/navigation'
import Link from 'next/link'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'

export const metadata = {
  title: 'Account suspended — Ominvo',
  robots: { index: false, follow: false },
}

export default async function BlockedPage() {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()

  if (!user) {
    return (
      <div className="min-h-screen bg-[#0A0A0A] text-white flex flex-col">
        <SiteHeader />
        <main className="flex-1 flex items-center justify-center px-4 py-16">
          <div className="max-w-2xl w-full bg-white/5 border border-white/10 rounded-2xl p-8">
            <p className="text-xs uppercase tracking-widest text-gray-500 mb-4">Account notice</p>
            <h1 className="font-serif text-3xl text-white mb-4">Account suspended</h1>
            <p className="text-gray-400 leading-relaxed mb-6">
              If your Ominvo account has been suspended, check the email we sent you for the reason and an appeal link.
              The email comes from <span className="text-white">notices@ominvo.com</span>.
            </p>
            <p className="text-gray-500 text-sm">
              If you think this is a mistake, email{' '}
              <a href="mailto:support@ominvo.com" className="text-white underline">support@ominvo.com</a>.
            </p>
          </div>
        </main>
        <SiteFooter />
      </div>
    )
  }

  const db = createServiceClient()

  const { data: membership } = await db
    .from('business_members')
    .select('business_id')
    .eq('user_id', user.id)
    .eq('role', 'owner')
    .limit(1)
    .maybeSingle()

  if (!membership) {
    redirect('/dashboard')
  }

  const { data: blockRow } = await db
    .from('blocked_businesses')
    .select('id, reason, blocked_at')
    .eq('business_id', membership.business_id)
    .is('lifted_at', null)
    .order('blocked_at', { ascending: false })
    .limit(1)
    .maybeSingle()

  if (!blockRow) {
    redirect('/dashboard')
  }

  const expiryDate = new Date(blockRow.blocked_at)
  expiryDate.setDate(expiryDate.getDate() + 30)
  const daysLeft = Math.max(0, Math.ceil((expiryDate.getTime() - Date.now()) / (1000 * 60 * 60 * 24)))
  const appealUrl = `/appeal/${blockRow.id}`

  const { data: existingAppeal } = await db
    .from('appeals')
    .select('id, status, submitted_at')
    .eq('blocked_business_id', blockRow.id)
    .maybeSingle()

  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white flex flex-col">
      <SiteHeader />
      <main className="flex-1 flex items-center justify-center px-4 py-16">
        <div className="max-w-2xl w-full">
          <p className="text-xs uppercase tracking-widest text-gray-500 mb-4">Account notice</p>
          <h1 className="font-serif text-3xl text-white mb-6">Account suspended</h1>

          <div className="bg-white/5 border border-white/10 rounded-2xl p-8 mb-6">
            <p className="text-xs uppercase tracking-widest text-gray-500 mb-3">Reason</p>
            <p className="text-gray-300 leading-relaxed">{blockRow.reason}</p>
          </div>

          {existingAppeal ? (
            <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
              <p className="text-sm text-gray-400 mb-1">
                Appeal submitted{' '}
                {new Date(existingAppeal.submitted_at).toLocaleDateString('en-US', {
                  year: 'numeric', month: 'long', day: 'numeric',
                })}
              </p>
              <p className="text-sm">
                Status:{' '}
                <span className={
                  existingAppeal.status === 'approved' ? 'text-green-400' :
                  existingAppeal.status === 'denied' ? 'text-red-400' :
                  'text-[#F5B84B]'
                }>
                  {existingAppeal.status.charAt(0).toUpperCase() + existingAppeal.status.slice(1)}
                </span>
              </p>
            </div>
          ) : daysLeft > 0 ? (
            <div className="flex items-start justify-between gap-4 bg-white/5 border border-white/10 rounded-2xl p-6">
              <div>
                <p className="text-white font-medium mb-1">Submit an appeal</p>
                <p className="text-gray-400 text-sm">{daysLeft} day{daysLeft !== 1 ? 's' : ''} remaining in your appeal window.</p>
              </div>
              <Link
                href={appealUrl}
                className="flex-shrink-0 px-4 py-2 bg-white text-black text-sm font-semibold rounded-full hover:bg-gray-100 transition-colors"
              >
                Appeal
              </Link>
            </div>
          ) : (
            <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
              <p className="text-gray-400 text-sm">Your 30-day appeal window has closed. This decision is final.</p>
            </div>
          )}

          <p className="text-gray-600 text-xs mt-6 text-center">
            Questions? Email{' '}
            <a href="mailto:support@ominvo.com" className="text-gray-400 underline">support@ominvo.com</a>
          </p>
        </div>
      </main>
      <SiteFooter />
    </div>
  )
}
