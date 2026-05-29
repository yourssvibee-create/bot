import type { Metadata } from 'next'
import { notFound } from 'next/navigation'
import { INDUSTRY_DATA } from '@/components/industries/IndustryData'
import IndustryPage from '@/components/industries/IndustryPage'

type Props = { params: Promise<{ industry: string }> }

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { industry } = await params
  const data = INDUSTRY_DATA[industry]
  if (!data) return { title: 'Not Found' }
  return {
    title: `Ominvo for ${data.name} — AI Review Management`,
    description: `See how Ominvo helps ${data.name.toLowerCase()} manage Google reviews, respond faster, and protect their reputation.`,
  }
}

export default async function IndustryPageRoute({ params }: Props) {
  const { industry } = await params
  const data = INDUSTRY_DATA[industry]
  if (!data || !data.heroHeadline || data.heroHeadline === 'Coming soon.') {
    notFound()
  }
  return <IndustryPage data={data} />
}
