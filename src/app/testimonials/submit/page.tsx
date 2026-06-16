import { redirect } from 'next/navigation'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import { requireMember } from '@/lib/auth/require-member'
import SubmitForm from './SubmitForm'

export const metadata = {
  title: 'Share your experience — Ominvo',
}

export default async function TestimonialsSubmitPage() {
  const auth = await requireMember()
  if (auth.error) {
    redirect('/login?redirectTo=/testimonials/submit')
  }

  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      <main className="px-4 sm:px-6 md:px-12 py-20">
        <div className="max-w-xl mx-auto">
          <p className="font-sans text-xs tracking-[0.2em] uppercase text-[#F5B84B] font-medium mb-4">
            TESTIMONIALS
          </p>
          <h1 className="font-serif text-3xl sm:text-4xl text-white font-bold mb-2">
            Share your experience
          </h1>
          <p className="text-gray-400 text-sm mb-10">
            Tell us what you think of Ominvo. Approved testimonials may appear on our homepage.
          </p>
          <SubmitForm />
        </div>
      </main>

      <SiteFooter />
    </div>
  )
}
