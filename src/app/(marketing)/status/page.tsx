import StatusClient from './StatusClient'

export const metadata = {
  title: 'System Status | Ominvo',
  description: 'Live status of Ominvo services — uptime, response times, and incident history.',
}

export default async function StatusPage() {
  // Fetch on server for initial render (absolute URL required in server components)
  const baseUrl = process.env.NEXT_PUBLIC_APP_URL ?? 'https://ominvo.com'
  let initialData = null
  try {
    const res = await fetch(`${baseUrl}/api/status`, { cache: 'no-store' })
    if (res.ok) initialData = await res.json()
  } catch {
    // StatusClient will retry on mount
  }
  return <StatusClient initialData={initialData} />
}
