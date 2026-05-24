'use client'

import StatsBar from '@/components/dashboard/StatsBar'
import RoiCards from '@/components/dashboard/RoiCards'
import RatingTrend from '@/components/dashboard/RatingTrend'
import type { Review } from '@/types/reviews'

const NOW = new Date('2026-05-23T12:00:00Z')
const DAY = 86400000

function daysAgo(n: number) {
  return new Date(NOW.getTime() - n * DAY)
}

const REVIEWS: Review[] = [
  { id: 1, name: 'Sarah Mitchell', rating: 5, text: 'Absolutely love this place! The staff is incredibly warm and the results were amazing. Will definitely be coming back.', createdAt: daysAgo(2),  replied: true  },
  { id: 2, name: 'James Kowalski', rating: 2, text: 'Waited 45 minutes past my appointment. The service itself was okay but the time management needs serious work.',                createdAt: daysAgo(3),  replied: false },
  { id: 3, name: 'Emily Carter',   rating: 5, text: "Best salon experience I've had. Clean, professional, and the team really listens to what you want.",                             createdAt: daysAgo(5),  replied: true  },
  { id: 4, name: 'Tom Nguyen',     rating: 4, text: 'Good experience overall. The ambiance is great and staff is friendly. Pricing is a bit on the higher side.',                      createdAt: daysAgo(7),  replied: false },
  { id: 5, name: 'Rachel Burns',   rating: 1, text: "Very disappointed. My appointment was cancelled last minute with no explanation. Won't be returning.",                           createdAt: daysAgo(8),  replied: false },
  { id: 6, name: 'Marcus Webb',    rating: 5, text: 'Phenomenal service as always! They really go above and beyond for their customers.',                                             createdAt: daysAgo(14), replied: true  },
  { id: 7, name: 'Priya Sharma',   rating: 4, text: 'Friendly staff and solid service. Booking process could be smoother.',                                                           createdAt: daysAgo(38), replied: true  },
  { id: 8, name: 'David Park',     rating: 3, text: 'Average experience. Not bad, not great. The location is convenient at least.',                                                   createdAt: daysAgo(45), replied: true  },
]

interface Props {
  totalPostedReplies: number
}

export default function DashboardClient({ totalPostedReplies }: Props) {
  return (
    <>
      <StatsBar reviews={REVIEWS} now={NOW} />
      <RoiCards totalPostedReplies={totalPostedReplies} />
      <RatingTrend reviews={REVIEWS} now={NOW} />
    </>
  )
}
