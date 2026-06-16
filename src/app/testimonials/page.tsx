import Link from 'next/link'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import { createServiceClient } from '@/lib/supabase/server'

type Testimonial = {
  id: string
  full_name: string
  review_text: string
  business_type: string
  other_business_type: string | null
  created_at: string
}

export const metadata = {
  title: 'Testimonials — Ominvo',
  description: 'Real feedback from business owners using Ominvo.',
}

export default async function TestimonialsPage() {
  const db = createServiceClient()
  const { data } = await db
    .from('testimonials')
    .select('id, full_name, review_text, business_type, other_business_type, created_at')
    .eq('status', 'approved')
    .order('created_at', { ascending: false })

  const testimonials = (data ?? []) as Testimonial[]

  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      <main className="px-4 sm:px-6 md:px-12 py-20 sm:py-28">
        <div className="max-w-5xl mx-auto">
          <p className="font-sans text-xs tracking-[0.2em] uppercase text-[#F5B84B] font-medium mb-4 text-center">
            TESTIMONIALS
          </p>
          <h1
            className="font-serif text-4xl sm:text-5xl text-white font-bold leading-tight mb-4 text-center"
            style={{
              background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)',
              WebkitBackgroundClip: 'text',
              backgroundClip: 'text',
              color: 'transparent',
            }}
          >
            What users are saying.
          </h1>
          <p className="font-sans text-gray-400 text-base max-w-xl mx-auto text-center mb-6">
            Real feedback from business owners using Ominvo.
          </p>
          <div className="text-center mb-16">
            <Link
              href="/testimonials/submit"
              className="inline-block border border-[#F5B84B]/40 text-[#F5B84B] px-6 py-2.5 rounded-full text-sm hover:bg-[#F5B84B]/10 transition-colors"
            >
              Share your experience →
            </Link>
          </div>

          {testimonials.length === 0 ? (
            <p className="text-center text-gray-500 text-sm py-20">
              No testimonials yet. Be the first to share your experience.
            </p>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
              {testimonials.map(t => (
                <div key={t.id} className="bg-white/5 border border-white/10 rounded-xl p-6">
                  <p className="text-white text-sm italic leading-relaxed mb-4">
                    &ldquo;{t.review_text}&rdquo;
                  </p>
                  <div className="flex items-center justify-between gap-2 flex-wrap">
                    <span className="text-sm font-medium text-gray-300">{t.full_name}</span>
                    <span className="text-xs font-medium text-[#F5B84B] bg-[#F5B84B]/10 px-2.5 py-1 rounded-full">
                      {t.other_business_type ?? t.business_type}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </main>

      <SiteFooter />
    </div>
  )
}
