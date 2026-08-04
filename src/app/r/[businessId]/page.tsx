import type { Metadata } from 'next'
import { notFound } from 'next/navigation'
import { createClient } from '@/lib/supabase/server'

type PageProps = {
  params: Promise<{ businessId: string }>
}

type BusinessInfo = {
  id: string
  name: string
  review_url: string | null
  slug: string | null
}

async function fetchBusiness(businessId: string): Promise<BusinessInfo | null> {
  const supabase = await createClient()
  const { data, error } = await supabase.rpc('get_public_business_info', {
    business_id: businessId,
  })
  if (error) {
    console.error('get_public_business_info RPC error:', error)
    return null
  }
  if (!data) return null
  const rows = data as BusinessInfo[]
  if (rows.length === 0) return null
  return rows[0]
}

export async function generateMetadata({ params }: PageProps): Promise<Metadata> {
  const { businessId } = await params
  const business = await fetchBusiness(businessId)
  const noindex = { robots: { index: false, follow: false } }

  if (!business) {
    return { title: 'Not found', ...noindex }
  }

  return {
    title: `${business.name} — Leave a review`,
    description: `Leave a Google review for ${business.name}.`,
    ...noindex,
  }
}

export default async function ReviewLandingPage({ params }: PageProps) {
  const { businessId } = await params
  const business = await fetchBusiness(businessId)

  if (!business) {
    notFound()
  }

  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-black text-white px-6 py-12">
      <div className="max-w-md w-full text-center">
        <h1 className="font-serif text-3xl font-bold">{business.name}</h1>

        <p className="font-sans text-2xl font-bold mt-6">Thanks for visiting!</p>
        <p className="font-sans mt-3 text-white/70">
          Would you mind leaving us a quick Google review?
        </p>

        {business.review_url ? (
          <>
            <a
              href={business.review_url}
              target="_blank"
              rel="noopener noreferrer"
              className="mt-8 block w-full text-center bg-[#F5B84B] text-black rounded-full py-3 text-sm font-bold hover:bg-[#e5a93b] transition-colors"
            >
              Write a Google review →
            </a>
            <p className="mt-4 text-xs text-white/50">
              Takes 30 seconds. It really helps a small business like ours.
            </p>
          </>
        ) : (
          <p className="mt-8 text-white/70">
            This business hasn&apos;t connected their Google profile yet. Please check back soon!
          </p>
        )}
      </div>

      <p className="mt-16 text-xs text-white/40">
        Powered by{' '}
        <a
          href="https://ominvo.com"
          target="_blank"
          rel="noopener noreferrer"
          className="underline hover:text-white/60"
        >
          Ominvo
        </a>
      </p>
    </div>
  )
}
