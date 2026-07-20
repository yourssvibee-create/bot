import type { Metadata } from 'next'
import WaitlistForm from '@/components/home/WaitlistForm'

export const metadata: Metadata = {
  title: 'Join the Ominvo private beta — 20 spots, $30/mo locked for life',
  description: 'AI drafts your Google review replies in your voice. Private beta opens July 23, 2026. Lock in $30/month for life — 20 spots.',
}

export default function WaitlistPage() {
  return <WaitlistForm />
}
