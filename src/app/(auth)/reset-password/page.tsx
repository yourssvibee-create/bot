import { Suspense } from 'react'
import Link from 'next/link'
import Image from 'next/image'
import ResetPasswordForm from './ResetPasswordForm'
import AuthSunEffect from '@/components/home/AuthSunEffect'

export const metadata = { title: 'Set new password — Ominvo' }

export default function ResetPasswordPage() {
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
          <Link href="/login" className="text-white hover:underline">
            Sign in
          </Link>
        </span>
      </header>

      {/* Centered card */}
      <div className="relative z-10 flex flex-1 items-center justify-center px-6 py-12">
        <Suspense fallback={
          <div className="w-full max-w-sm">
            <div className="rounded-xl border border-white/[0.12] bg-white/[0.03] px-8 py-10 flex items-center justify-center">
              <p className="text-gray-400 text-sm">Verifying your reset link...</p>
            </div>
          </div>
        }>
          <ResetPasswordForm />
        </Suspense>
      </div>
    </div>
  )
}
