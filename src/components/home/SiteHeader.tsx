'use client'

import { useState, useEffect } from 'react'
import Image from 'next/image'
import Link from 'next/link'
import { ChevronDown, Menu, X } from 'lucide-react'

export default function SiteHeader() {
  const [barVisible, setBarVisible] = useState(true)
  const [mobileOpen, setMobileOpen] = useState(false)
  const [activeDropdown, setActiveDropdown] = useState<'product' | 'industries' | null>(null)

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      const target = e.target as HTMLElement
      if (!target.closest('[data-dropdown]')) {
        setActiveDropdown(null)
      }
    }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [])

  return (
    <div>
      {/* ANNOUNCEMENT BAR */}
      {barVisible && (
        <div className="bg-[#0e0c08] border-b border-[#F5B84B]/20 py-2.5 px-4 md:px-8">
          <div className="flex items-center justify-between gap-4">
            <div className="flex items-center gap-3 flex-1 justify-center">
              <span className="w-2 h-2 rounded-full bg-[#F5B84B] animate-pulse flex-shrink-0" />
              <span className="text-sm text-gray-300">
                Ominvo beta launches{' '}
                <span className="font-semibold text-white">July 23, 2026</span>
                {' '}— only 10 spots remain{' '}
                <a
                  href="/waitlist"
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-[#F5B84B] font-medium hover:underline"
                >
                  Join the waitlist →
                </a>
              </span>
            </div>
            <button
              onClick={() => setBarVisible(false)}
              className="flex-shrink-0 text-gray-500 hover:text-white transition-colors p-1"
            >
              <span className="text-sm">✕</span>
            </button>
          </div>
        </div>
      )}

      {/* MAIN NAV */}
      <div className="sticky top-0 z-50 bg-[#0A0A0A]/90 backdrop-blur-md border-b border-white/[0.06]">
        <div className="flex items-center justify-between px-6 md:px-10 h-16">

          {/* LEFT — Logo */}
          <a href="/" className="flex items-center gap-2.5 flex-shrink-0">
            <Image
              src="/brand/ominvo-logo-horizontal.svg"
              alt="Ominvo"
              width={130}
              height={32}
              priority
            />
          </a>

          {/* CENTER — Desktop nav */}
          <div className="hidden md:flex items-center gap-1">

            {/* Product dropdown */}
            <div className="relative" data-dropdown>
              <button
                onClick={() => setActiveDropdown(activeDropdown === 'product' ? null : 'product')}
                className="flex items-center gap-1.5 px-3 py-2 text-sm text-gray-300 hover:text-white transition-colors rounded-lg hover:bg-white/[0.04]"
              >
                Product
                <ChevronDown className="w-3.5 h-3.5 text-gray-500" />
              </button>
              {activeDropdown === 'product' && (
                <div className="absolute top-full left-0 mt-1 w-56 bg-[#111111] border border-white/[0.08] rounded-xl shadow-2xl overflow-hidden py-1">
                  {[
                    { label: 'Instant Alerts', href: '/features/instant-alerts' },
                    { label: 'AI Replies', href: '/features/ai-replies' },
                    { label: 'Analytics Dashboard', href: '/features/analytics-dashboard' },
                    { label: 'Smart Filters', href: '/features/smart-filters' },
                    { label: 'Alert Preferences', href: '/features/alert-preferences' },
                    { label: 'Review Generation', href: '/features/review-generation' },
                    { label: 'Competitor Tracking', href: '/features/competitor-tracking' },
                  ].map(item => (
                    <a
                      key={item.label}
                      href={item.href}
                      className="block px-4 py-2.5 text-sm text-gray-300 hover:text-white hover:bg-white/[0.04] transition-colors"
                    >
                      {item.label}
                    </a>
                  ))}
                </div>
              )}
            </div>

            {/* Industries dropdown */}
            <div className="relative" data-dropdown>
              <button
                onClick={() => setActiveDropdown(activeDropdown === 'industries' ? null : 'industries')}
                className="flex items-center gap-1.5 px-3 py-2 text-sm text-gray-300 hover:text-white transition-colors rounded-lg hover:bg-white/[0.04]"
              >
                Industries
                <ChevronDown className="w-3.5 h-3.5 text-gray-500" />
              </button>
              {activeDropdown === 'industries' && (
                <div className="absolute top-full left-0 mt-1 w-56 bg-[#111111] border border-white/[0.08] rounded-xl shadow-2xl overflow-hidden py-1">
                  {[
                    { label: 'Salons & Barbers', href: '/industries/salons' },
                    { label: 'Restaurants & Cafes', href: '/industries/restaurants' },
                    { label: 'Gyms & Studios', href: '/industries/gyms' },
                    { label: 'Dental Offices', href: '/industries/dental' },
                    { label: 'Med Spas', href: '/industries/med-spas' },
                    { label: 'Auto Services', href: '/industries/auto-services' },
                    { label: 'Home Services', href: '/industries/home-services' },
                  ].map(item => (
                    <a
                      key={item.label}
                      href={item.href}
                      className="flex items-center justify-between px-4 py-2.5 text-sm text-gray-300 hover:text-white hover:bg-white/[0.04] transition-colors"
                    >
                      {item.label}
                    </a>
                  ))}
                </div>
              )}
            </div>

            <a href="/how-it-works" className="px-3 py-2 text-sm text-gray-300 hover:text-white transition-colors rounded-lg hover:bg-white/[0.04]">
              How it works
            </a>
            <a href="/pricing" className="px-3 py-2 text-sm text-gray-300 hover:text-white transition-colors rounded-lg hover:bg-white/[0.04]">
              Pricing
            </a>
            <Link href="/lifetime" className="px-3 py-2 text-sm text-gray-300 hover:text-white transition-colors rounded-lg hover:bg-white/[0.04]">
              Lifetime Deal
            </Link>
            <Link href="/roi-calculator" className="px-3 py-2 text-sm text-gray-300 hover:text-white transition-colors rounded-lg hover:bg-white/[0.04]">
              ROI
            </Link>
            <Link href="/why-us" className="px-3 py-2 text-sm text-gray-300 hover:text-white transition-colors rounded-lg hover:bg-white/[0.04]">
              Why Ominvo
            </Link>
            <Link href="/faq" className="px-3 py-2 text-sm text-gray-300 hover:text-white transition-colors rounded-lg hover:bg-white/[0.04]">
              FAQ
            </Link>
          </div>

          {/* RIGHT — Desktop CTA */}
          <div className="hidden md:flex items-center gap-4">
            <a href="/login" className="text-sm text-gray-300 hover:text-white transition-colors">
              Sign in
            </a>
            <a
              href="/waitlist"
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-2 px-5 py-2 border border-[#F5B84B]/60 rounded-full text-sm font-medium text-[#F5B84B] hover:bg-[#F5B84B] hover:text-black transition-all duration-300"
            >
              JOIN WAITLIST →
            </a>
          </div>

          {/* MOBILE — Hamburger */}
          <div className="md:hidden flex items-center">
            <button
              onClick={() => setMobileOpen(!mobileOpen)}
              className="p-2 text-gray-300 hover:text-white"
            >
              {mobileOpen ? <X size={20} /> : <Menu size={20} />}
            </button>
          </div>
        </div>

        {/* MOBILE MENU */}
        {mobileOpen && (
          <div className="absolute top-full left-0 right-0 bg-[#0A0A0A] border-b border-white/[0.06] pb-4 px-6 md:hidden">
            <p className="py-3 text-sm border-b border-white/[0.04] text-gray-500 font-medium">Product</p>
            {[
              { label: 'Instant Alerts', href: '/features/instant-alerts' },
              { label: 'AI Replies', href: '/features/ai-replies' },
              { label: 'Analytics', href: '/features/analytics-dashboard' },
              { label: 'Smart Filters', href: '/features/smart-filters' },
              { label: 'Alert Preferences', href: '/features/alert-preferences' },
              { label: 'Review Generation', href: '/features/review-generation' },
              { label: 'Competitor Tracking', href: '/features/competitor-tracking' },
            ].map(item => (
              <a key={item.label} href={item.href} className="block pl-4 py-3 text-sm border-b border-white/[0.04] text-gray-300 hover:text-white transition-colors">
                {item.label}
              </a>
            ))}
            <p className="py-3 text-sm border-b border-white/[0.04] text-gray-500 font-medium">Industries</p>
            {[
              { label: 'Salons & Barbers', href: '/industries/salons' },
              { label: 'Restaurants', href: '/industries/restaurants' },
              { label: 'Gyms', href: '/industries/gyms' },
              { label: 'Dental Offices', href: '/industries/dental' },
              { label: 'Med Spas', href: '/industries/med-spas' },
              { label: 'Auto Services', href: '/industries/auto-services' },
              { label: 'Home Services', href: '/industries/home-services' },
            ].map(item => (
              <a key={item.label} href={item.href} className="block pl-4 py-3 text-sm border-b border-white/[0.04] text-gray-300 hover:text-white transition-colors">
                {item.label}
              </a>
            ))}
            <a href="/how-it-works" className="block py-3 text-sm border-b border-white/[0.04] text-gray-300 hover:text-white transition-colors" onClick={() => setMobileOpen(false)}>
              How it works
            </a>
            <a href="/pricing" className="block py-3 text-sm border-b border-white/[0.04] text-gray-300 hover:text-white transition-colors" onClick={() => setMobileOpen(false)}>
              Pricing
            </a>
            <Link href="/lifetime" className="block py-3 text-sm border-b border-white/[0.04] text-gray-300 hover:text-white transition-colors" onClick={() => setMobileOpen(false)}>
              Lifetime Deal
            </Link>
            <Link href="/roi-calculator" className="block py-3 text-sm border-b border-white/[0.04] text-gray-300 hover:text-white transition-colors" onClick={() => setMobileOpen(false)}>
              ROI
            </Link>
            <Link href="/why-us" className="block py-3 text-sm border-b border-white/[0.04] text-gray-300 hover:text-white transition-colors" onClick={() => setMobileOpen(false)}>
              Why Ominvo
            </Link>
            <Link href="/faq" className="block py-3 text-sm border-b border-white/[0.04] text-gray-300 hover:text-white transition-colors" onClick={() => setMobileOpen(false)}>
              FAQ
            </Link>
            <a href="/login" className="block py-3 text-sm border-b border-white/[0.04] text-gray-300 hover:text-white transition-colors">
              Sign in
            </a>
            <a
              href="/waitlist"
              target="_blank"
              rel="noopener noreferrer"
              className="mt-4 flex items-center justify-center gap-2 px-5 py-2.5 border border-[#F5B84B]/60 rounded-full text-sm font-medium text-[#F5B84B] hover:bg-[#F5B84B] hover:text-black transition-all duration-300 w-full"
            >
              JOIN WAITLIST →
            </a>
          </div>
        )}
      </div>
    </div>
  )
}
