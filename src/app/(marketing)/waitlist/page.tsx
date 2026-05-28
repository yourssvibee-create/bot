import type { Metadata } from 'next'
import WaitlistForm from '@/components/home/WaitlistForm'

export const metadata: Metadata = {
  title: 'Join the Waitlist — Ominvo',
  description: 'Get early access to Ominvo. 20 private beta spots for small business owners.',
}

export default function WaitlistPage() {
  return <WaitlistForm />
}
