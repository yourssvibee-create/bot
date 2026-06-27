'use client'

import { Loader2 } from 'lucide-react'

interface SignupWarningModalProps {
  onContinue: () => void
  onCancel: () => void
  loading: boolean
}

export default function SignupWarningModal({ onContinue, onCancel, loading }: SignupWarningModalProps) {
  return (
    <div className="fixed inset-0 bg-black/60 z-50 flex items-center justify-center px-4">
      <div className="w-full max-w-sm rounded-xl border border-white/[0.12] bg-[#161616] px-8 py-8">
        <h3 className="font-serif text-lg font-semibold text-white mb-2">
          Multiple signups detected
        </h3>
        <p className="text-sm text-gray-400 mb-6 leading-relaxed">
          We noticed several recent signups from your network. Each business needs its own account — are you sure you want to create a new one?
        </p>
        <div className="flex flex-col gap-2">
          <button
            onClick={onContinue}
            disabled={loading}
            className="w-full rounded-lg border border-white/30 bg-transparent text-white font-medium text-sm px-4 py-3 hover:bg-white/5 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
          >
            {loading && <Loader2 size={14} className="animate-spin" />}
            {loading ? 'Creating account...' : 'Continue anyway'}
          </button>
          <button
            onClick={onCancel}
            disabled={loading}
            className="w-full rounded-lg text-gray-400 font-medium text-sm px-4 py-3 hover:text-white transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Cancel
          </button>
        </div>
      </div>
    </div>
  )
}
