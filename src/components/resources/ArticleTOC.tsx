'use client'

import { useEffect, useState } from 'react'

type Heading = {
  id: string
  text: string
}

function slugify(text: string): string {
  return text
    .toLowerCase()
    .replace(/[^a-z0-9\s-]/g, '')
    .trim()
    .replace(/\s+/g, '-')
}

export function ArticleTOC() {
  const [headings, setHeadings] = useState<Heading[]>([])
  const [activeId, setActiveId] = useState<string | null>(null)

  useEffect(() => {
    const article = document.querySelector('article')
    if (!article) return

    const elements = Array.from(article.querySelectorAll('h2'))
    if (elements.length === 0) return

    const seen = new Map<string, number>()
    const collected: Heading[] = elements.map(el => {
      const text = el.textContent ?? ''
      let id = el.id
      if (!id) {
        const base = slugify(text)
        const count = seen.get(base) ?? 0
        seen.set(base, count + 1)
        id = count === 0 ? base : `${base}-${count}`
        el.id = id
      }
      ;(el as HTMLElement).style.scrollMarginTop = '100px'
      return { id, text }
    })

    setHeadings(collected)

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

  if (headings.length === 0) return null

  return (
    <nav
      aria-label="Table of contents"
      className="hidden lg:block w-56 flex-shrink-0 sticky top-24 max-h-[calc(100vh-8rem)] overflow-y-auto"
    >
      <p className="text-[10px] uppercase tracking-wide text-gray-500 mb-4">On this page</p>
      <ul className="space-y-3">
        {headings.map(heading => {
          const isActive = heading.id === activeId
          return (
            <li key={heading.id}>
              <a
                href={`#${heading.id}`}
                className={
                  isActive
                    ? 'block text-sm text-[#F5B84B] border-l-2 border-[#F5B84B] pl-3'
                    : 'block text-sm text-gray-400 hover:text-white transition-colors border-l-2 border-transparent pl-3'
                }
              >
                {heading.text}
              </a>
            </li>
          )
        })}
      </ul>
    </nav>
  )
}
