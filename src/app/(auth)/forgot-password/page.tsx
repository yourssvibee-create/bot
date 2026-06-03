import Link from 'next/link'
import Image from 'next/image'
import ForgotPasswordForm from './ForgotPasswordForm'
import AuthSunEffect from '@/components/home/AuthSunEffect'

export const metadata = { title: 'Reset password — Ominvo' }

export default function ForgotPasswordPage() {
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
          Remember your password?{' '}
          <Link href="/login" className="text-white hover:underline">
            Sign in
          </Link>
        </span>
      </header>

      {/* Centered card */}
      <div className="relative z-10 flex flex-1 items-center justify-center px-6 py-12">
        <ForgotPasswordForm />
      </div>
    </div>
  )
}
