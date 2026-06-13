import Link from 'next/link'
import Image from 'next/image'
import { createClient } from '@/lib/supabase/server'
import AcceptInviteClient from './AcceptInviteClient'

export const metadata = { title: 'Accept Invitation — Ominvo' }

export default async function AcceptInvitePage({
  searchParams,
}: {
  searchParams: Promise<{ [key: string]: string | string[] | undefined }>
}) {
  const params = await searchParams
  const raw = Array.isArray(params.token) ? params.token[0] : params.token
  const token = typeof raw === 'string' && raw.trim() ? raw.trim() : null

  const supabase = await createClient()
  const {
    data: { user },
  } = await supabase.auth.getUser()

  return (
    <div className="min-h-screen bg-ominvo-black flex flex-col">
      <header className="flex items-center px-6 py-5 md:px-12 border-b border-white/[0.08]">
        <Link href="/">
          <Image
            src="/brand/ominvo-logo-horizontal.svg"
            alt="Ominvo"
            width={140}
            height={36}
            priority
          />
        </Link>
      </header>

      <div className="flex flex-1 items-center justify-center px-6 py-16">
        <div className="w-full max-w-md">
          {!token ? (
            <InvalidCard />
          ) : !user ? (
            <UnauthCard token={token} />
          ) : (
            <AcceptInviteClient token={token} userEmail={user.email ?? ''} />
          )}
        </div>
      </div>
    </div>
  )
}

function InvalidCard() {
  return (
    <div className="bg-white/5 border border-white/10 rounded-2xl p-8 text-center">
      <p className="text-white font-serif text-xl font-semibold mb-3">Invalid invite link</p>
      <p className="text-gray-400 text-sm mb-8">
        This invite link is missing or malformed. Ask your team owner for a new one.
      </p>
      <Link
        href="/"
        className="text-gray-400 text-sm hover:text-white transition-colors"
      >
        ← Back to home
      </Link>
    </div>
  )
}

function UnauthCard({ token }: { token: string }) {
  const redirectPath = `/accept-invite?token=${encodeURIComponent(token)}`
  return (
    <div className="bg-white/5 border border-white/10 rounded-2xl p-8">
      <p className="text-white font-serif text-xl font-semibold mb-2">Team invitation</p>
      <p className="text-gray-400 text-sm mb-8">
        Sign in or create an account to accept this invitation.
      </p>
      <div className="flex flex-col gap-3">
        <Link
          href={`/login?redirectTo=${encodeURIComponent(redirectPath)}`}
          className="w-full inline-flex items-center justify-center bg-white text-black rounded-full px-5 py-2.5 text-sm font-medium hover:bg-gray-100 transition-colors"
        >
          Sign in
        </Link>
        <Link
          href={`/signup?redirectTo=${encodeURIComponent(redirectPath)}`}
          className="w-full inline-flex items-center justify-center border border-white/20 text-white rounded-full px-5 py-2.5 text-sm hover:bg-white/5 hover:border-white/40 transition-colors"
        >
          Create an account
        </Link>
      </div>
    </div>
  )
}
