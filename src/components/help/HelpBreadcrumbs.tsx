import Link from 'next/link'

type BreadcrumbItem = {
  label: string
  href?: string
}

export default function HelpBreadcrumbs({ items }: { items: BreadcrumbItem[] }) {
  return (
    <nav className="flex items-center gap-2 text-sm mb-6 flex-wrap">
      <Link href="/" className="text-gray-500 hover:text-[#F5B84B] transition-colors">
        Home
      </Link>
      <span className="text-gray-700">/</span>
      {items.map((item, i) => {
        const isLast = i === items.length - 1
        return (
          <span key={i} className="flex items-center gap-2">
            {item.href && !isLast ? (
              <Link href={item.href} className="text-gray-500 hover:text-[#F5B84B] transition-colors">
                {item.label}
              </Link>
            ) : (
              <span className="text-white font-medium">{item.label}</span>
            )}
            {!isLast && <span className="text-gray-700">/</span>}
          </span>
        )
      })}
    </nav>
  )
}
