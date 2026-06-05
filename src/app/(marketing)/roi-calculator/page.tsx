import { Suspense } from 'react'
import RoiCalculatorClient from './RoiCalculatorClient'

export const metadata = {
  title: 'ROI Calculator — Ominvo',
  description: 'See exactly what review management is worth to your business. Transparent math, real industry data, no black box.',
}

export default function Page() {
  return (
    <Suspense>
      <RoiCalculatorClient />
    </Suspense>
  )
}
