import Link from 'next/link'
import Image from 'next/image'
import LoginForm from './LoginForm'
import AuthSunEffect from '@/components/home/AuthSunEffect'
import { isSafeRedirect } from '@/lib/safe-redirect'

export const metadata = { title: 'Sign in — Ominvo' }

export default async function LoginPage({
  searchParams,
}: {
  searchParams: Promise<{ [key: string]: string | string[] | undefined }>
}) {
  const params = await searchParams
  const raw = Array.isArray(params.redirectTo) ? params.redirectTo[0] : params.redirectTo
  const safeRedirect = isSafeRedirect(raw)

  return (
    <div className="min-h-screen bg-ominvo-black flex flex-col relative overflow-hidden">
      <AuthSunEffect />

      {/* Nav */}
      <header className="relative z-10 flex items-center justify-between px-6 py-5 md:px-12">
        <Link href="/">
          <Image
            src="/brand/ominvo-logo-horizontal.svg"
            alt="Ominvo"
            width={140}
            height={36}
            priority
          />
        </Link>
        <span className="text-gray-400 text-sm">
          New to Ominvo?{' '}
          <Link href={safeRedirect ? `/signup?redirectTo=${encodeURIComponent(safeRedirect)}` : '/signup'} className="text-white hover:underline">
            Create an account
          </Link>
        </span>
      </header>

      {/* Centered card */}
      <div className="relative z-10 flex flex-1 items-center justify-center px-6 py-12">
        <LoginForm redirectTo={safeRedirect} />
      </div>
    </div>
  )
}
