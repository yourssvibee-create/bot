import { createServiceClient } from '@/lib/supabase/server'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import AppealForm from './AppealForm'

export const metadata = {
  title: 'Submit an appeal — Ominvo',
  robots: { index: false, follow: false },
}

type PageProps = {
  params: Promise<{ token: string }>
}

type RawBlockRow = {
  id: string
  business_id: string
  blocked_at: string
  businesses: { id: string; name: string | null } | null
}

export default async function AppealPage({ params }: PageProps) {
  const { token } = await params
  const db = createServiceClient()

  const { data: rawBlock } = await db
    .from('blocked_businesses')
    .select('id, business_id, blocked_at, businesses(id, name)')
    .eq('id', token)
    .is('lifted_at', null)
    .maybeSingle()

  const blockRow = rawBlock as unknown as RawBlockRow | null

  if (!blockRow) {
    return (
      <Shell>
        <p className="text-xs uppercase tracking-widest text-gray-500 mb-4">Appeal</p>
        <h1 className="font-serif text-3xl text-white mb-4">Link not found</h1>
        <p className="text-gray-400 leading-relaxed">
          This appeal link is invalid or has already been used. Check the suspension email for the correct link,
          or contact <a href="mailto:support@ominvo.com" className="text-white underline">support@ominvo.com</a>.
        </p>
      </Shell>
    )
  }

  const expiryDate = new Date(blockRow.blocked_at)
  expiryDate.setDate(expiryDate.getDate() + 30)

  if (expiryDate < new Date()) {
    return (
      <Shell>
        <p className="text-xs uppercase tracking-widest text-gray-500 mb-4">Appeal</p>
        <h1 className="font-serif text-3xl text-white mb-4">Appeal window closed</h1>
        <p className="text-gray-400 leading-relaxed">
          The 30-day appeal window for this suspension has expired. This decision is final.
        </p>
        <p className="text-gray-500 text-sm mt-4">
          If you believe this is an error, contact{' '}
          <a href="mailto:support@ominvo.com" className="text-gray-400 underline">support@ominvo.com</a>.
        </p>
      </Shell>
    )
  }

  const { data: existingAppeal } = await db
    .from('appeals')
    .select('id, status, submitted_at')
    .eq('blocked_business_id', token)
    .maybeSingle()

  const businessName = blockRow.businesses?.name ?? '(unknown)'

  if (existingAppeal) {
    return (
      <Shell>
        <p className="text-xs uppercase tracking-widest text-gray-500 mb-4">Appeal</p>
        <h1 className="font-serif text-3xl text-white mb-4">Appeal submitted</h1>
        <p className="text-gray-400 leading-relaxed mb-4">
          Your appeal for <span className="text-white">{businessName}</span> was submitted on{' '}
          {new Date(existingAppeal.submitted_at).toLocaleDateString('en-US', {
            year: 'numeric', month: 'long', day: 'numeric',
          })}.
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
        {existingAppeal.status === 'pending' && (
          <p className="text-gray-500 text-sm mt-3">We review appeals within 7 business days. You&apos;ll receive an email with the decision.</p>
        )}
      </Shell>
    )
  }

  return (
    <Shell>
      <p className="text-xs uppercase tracking-widest text-gray-500 mb-4">Appeal</p>
      <h1 className="font-serif text-3xl text-white mb-2">Submit an appeal</h1>
      <p className="text-gray-500 text-sm mb-6">
        For <span className="text-gray-300">{businessName}</span> — appeal window closes{' '}
        {expiryDate.toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric' })}
      </p>
      <AppealForm token={token} businessName={businessName} />
    </Shell>
  )
}

function Shell({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white flex flex-col">
      <SiteHeader />
      <main className="flex-1 flex items-center justify-center px-4 py-16">
        <div className="max-w-2xl w-full bg-white/5 border border-white/10 rounded-2xl p-8">
          {children}
        </div>
      </main>
      <SiteFooter />
    </div>
  )
}
