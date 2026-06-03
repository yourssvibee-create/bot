import { Suspense } from 'react'
import Link from 'next/link'
import Image from 'next/image'
import ResetPasswordForm from './ResetPasswordForm'

export const metadata = { title: 'Set new password — Ominvo' }

export default function ResetPasswordPage() {
  return (
    <div className="min-h-screen bg-ominvo-black flex flex-col relative">
      {/* Sunray SVG */}
      <svg
        className="absolute inset-0 w-full h-full z-0"
        viewBox="0 0 1440 900"
        preserveAspectRatio="none"
        aria-hidden="true"
        style={{ pointerEvents: 'none' }}
      >
        <g opacity="0.1" stroke="white" strokeWidth="1">
          <line x1="720" y1="0" x2="0" y2="300" />
          <line x1="720" y1="0" x2="0" y2="500" />
          <line x1="720" y1="0" x2="0" y2="700" />
          <line x1="720" y1="0" x2="0" y2="900" />
          <line x1="720" y1="0" x2="160" y2="900" />
          <line x1="720" y1="0" x2="320" y2="900" />
          <line x1="720" y1="0" x2="480" y2="900" />
          <line x1="720" y1="0" x2="640" y2="900" />
          <line x1="720" y1="0" x2="720" y2="900" />
          <line x1="720" y1="0" x2="800" y2="900" />
          <line x1="720" y1="0" x2="960" y2="900" />
          <line x1="720" y1="0" x2="1120" y2="900" />
          <line x1="720" y1="0" x2="1280" y2="900" />
          <line x1="720" y1="0" x2="1440" y2="900" />
        </g>
      </svg>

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
