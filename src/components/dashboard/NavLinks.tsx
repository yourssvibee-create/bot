'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { Settings } from 'lucide-react'

const links = [
  { label: 'Dashboard', href: '/dashboard' },
  { label: 'Reviews', href: '/reviews' },
  { label: 'Settings', href: '/settings' },
]

export default function NavLinks() {
  const pathname = usePathname()
  return (
    <nav className="hidden md:flex items-center gap-5">
      {links.map(({ label, href }) => (
        <Link
          key={href}
          href={href}
          className={`flex items-center gap-1.5 text-sm transition-colors ${
            pathname === href
              ? 'text-white font-medium'
              : 'text-gray-400 hover:text-white'
          }`}
        >
          {href === '/settings' && <Settings size={14} />}
          {label}
        </Link>
      ))}
    </nav>
  )
}
