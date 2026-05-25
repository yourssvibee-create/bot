import Link from 'next/link'
import UnsubscribeClient from './UnsubscribeClient'

export default async function UnsubscribePage({
  searchParams,
}: {
  searchParams: Promise<{ status?: string; uid?: string; token?: string }>
}) {
  const { status, uid, token } = await searchParams

  return (
    <div className="min-h-screen bg-[#0A0A0A] flex items-center justify-center px-4">
      <div className="max-w-md w-full">
        {status === 'success' ? (
          <div className="text-center">
            <div className="text-4xl mb-6">✓</div>
            <h1 className="font-serif text-2xl text-white mb-3">You&apos;ve been unsubscribed</h1>
            <p className="text-gray-400 text-sm mb-8">
              No more review alert emails. You can re-enable them anytime from Settings.
            </p>
            <Link
              href="/settings"
              className="inline-flex items-center bg-white text-black rounded-full px-6 py-2.5 text-sm font-medium hover:bg-gray-100 transition-colors"
            >
              Go to Settings
            </Link>
          </div>
        ) : status === 'invalid' ? (
          <div className="text-center">
            <div className="text-4xl mb-6">✕</div>
            <h1 className="font-serif text-2xl text-white mb-3">Invalid link</h1>
            <p className="text-gray-400 text-sm mb-8">
              This unsubscribe link is invalid or expired.
            </p>
            <Link
              href="/settings"
              className="inline-flex items-center bg-white text-black rounded-full px-6 py-2.5 text-sm font-medium hover:bg-gray-100 transition-colors"
            >
              Manage alerts in Settings
            </Link>
          </div>
        ) : uid && token ? (
          <div>
            <h1 className="font-serif text-2xl text-white mb-2">Unsubscribe from alerts</h1>
            <p className="text-gray-500 text-sm mb-6">
              You&apos;ll stop receiving review alert emails from Ominvo.
            </p>
            <UnsubscribeClient uid={uid} token={token} />
          </div>
        ) : (
          <div className="text-center">
            <h1 className="font-serif text-2xl text-white mb-3">Something went wrong</h1>
            <p className="text-gray-400 text-sm mb-8">
              We couldn&apos;t process your request. Manage alerts from Settings instead.
            </p>
            <Link
              href="/settings"
              className="inline-flex items-center bg-white text-black rounded-full px-6 py-2.5 text-sm font-medium hover:bg-gray-100 transition-colors"
            >
              Go to Settings
            </Link>
          </div>
        )}
      </div>
    </div>
  )
}
