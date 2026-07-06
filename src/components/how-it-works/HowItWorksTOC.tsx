'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'

type NavItem = {
  id: string
  label: string
}

const NAV_ITEMS: NavItem[] = [
  { id: 'how-it-works',   label: 'How it works' },
  { id: 'noob',           label: 'Noob — free' },
  { id: 'chad',           label: 'Chad — $24/mo' },
  { id: 'gigachad',       label: 'GigaChad — $79/mo' },
  { id: 'compare',        label: 'Compare all plans' },
  { id: 'platforms',      label: 'Platforms' },
  { id: 'get-started',    label: 'Get started' },
]

export function HowItWorksTOC() {
  const [activeId, setActiveId] = useState<string | null>(null)

  useEffect(() => {
    const elements = NAV_ITEMS
      .map(item => document.getElementById(item.id))
      .filter((el): el is HTMLElement => el !== null)
    if (elements.length === 0) return

    const observer = new IntersectionObserver(
      entries => {
        const visible = entries.filter(entry => entry.isIntersecting)
        if (visible.length === 0) return

        const topMost = visible.reduce((top, entry) =>
          entry.boundingClientRect.top < top.boundingClientRect.top ? entry : top
        )
        setActiveId(topMost.target.id)
      },
      { rootMargin: '-100px 0px -50% 0px' }
    )

    elements.forEach(el => observer.observe(el))

    return () => observer.disconnect()
  }, [])

  return (
    <nav
      aria-label="Table of contents"
      className="hidden lg:block w-56 flex-shrink-0 sticky top-24 max-h-[calc(100vh-8rem)] overflow-y-auto"
    >
      <p className="text-[10px] uppercase tracking-wide text-gray-500 mb-4">On this page</p>
      <ul className="space-y-3">
        {NAV_ITEMS.map(item => {
          const isActive = item.id === activeId
          return (
            <li key={item.id}>
              <a
                href={`#${item.id}`}
                className={
                  isActive
                    ? 'block text-sm text-[#F5B84B] border-l-2 border-[#F5B84B] pl-3'
                    : 'block text-sm text-gray-400 hover:text-white transition-colors border-l-2 border-transparent pl-3'
                }
              >
                {item.label}
              </a>
            </li>
          )
        })}
      </ul>
      <div className="mt-8 px-3">
        <Link
          href="/waitlist"
          className="block w-full text-center bg-[#F5B84B] text-black rounded-full px-4 py-2 text-xs font-bold hover:bg-[#e5a93b] transition-colors"
        >
          Join waitlist
        </Link>
      </div>
    </nav>
  )
}
