'use client'

import { TriangleAlert, X } from 'lucide-react'

interface Props {
  message: string
  onDismiss?: () => void
}

export default function ServiceOutageBanner({ message, onDismiss }: Props) {
  return (
    <div className="flex items-center gap-2 rounded-lg bg-amber-500/10 border border-amber-500/30 p-3 w-full">
      <TriangleAlert size={16} className="text-amber-200 flex-shrink-0" />
      <p className="text-amber-200 text-sm flex-1">{message}</p>
      {onDismiss && (
        <button
          onClick={onDismiss}
          className="text-amber-200 hover:text-amber-100 flex-shrink-0 transition-colors"
          aria-label="Dismiss"
        >
          <X size={14} />
        </button>
      )}
    </div>
  )
}
