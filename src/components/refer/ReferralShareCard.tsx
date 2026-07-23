'use client'

import { useState } from 'react'
import { Copy, Check } from 'lucide-react'
import { buildShareUrl } from '@/lib/referrals'

type Props = {
  code: string
  referrals: number
  discount: number
  flush?: boolean
}

export default function ReferralShareCard({ code, referrals, discount, flush = false }: Props) {
  const [copied, setCopied] = useState(false)
  const url = buildShareUrl(code)

  const copyLink = () => {
    navigator.clipboard.writeText(url)
    setCopied(true)
    setTimeout(() => setCopied(false), 1500)
  }

  return (
    <div className={flush ? "" : "rounded-2xl bg-white/[0.04] border border-[#F5B84B]/20 p-6"}>
      <h2 className={flush ? "font-serif text-base text-[#F5B84B] mb-3" : "font-serif text-lg text-[#F5B84B] mb-3"}>
        Your share link
      </h2>

      <div className="rounded-lg bg-black/40 border border-white/10 p-4 mb-4">
        <p className="text-xs text-gray-500 uppercase tracking-widest mb-2">Your link</p>
        <div className="flex items-center gap-2">
          <code className="text-[#F5B84B] text-sm font-mono break-all flex-1">
            {url}
          </code>
          <button
            type="button"
            onClick={copyLink}
            className="shrink-0 px-3 py-1.5 rounded-md bg-white/10 hover:bg-white/20 transition-colors text-xs flex items-center gap-1"
          >
            {copied ? <><Check className="w-3 h-3" /> Copied</> : <><Copy className="w-3 h-3" /> Copy</>}
          </button>
        </div>
      </div>

      {referrals === 0 ? (
        <p className="text-gray-400 text-sm leading-relaxed mb-5">
          Share this link. Every business that signs up through it takes 5% off your monthly bill — up to 10% at six referrals.
        </p>
      ) : (
        <p className="text-gray-400 text-sm leading-relaxed mb-5">
          Every business that signs up through your link drops your monthly bill. Currently at {discount}% off ({referrals} referral{referrals === 1 ? '' : 's'}).
          {' '}
          {6 - referrals > 0 ? `${6 - referrals} more to hit the 10% cap.` : `You're at the cap.`}
        </p>
      )}

      <div className="grid grid-cols-4 gap-2">
        <a
          href={`https://twitter.com/intent/tweet?text=${encodeURIComponent("I've been using Ominvo for Google review management. If you sign up through my link, we both help each other out.")}&url=${encodeURIComponent(url)}`}
          target="_blank"
          rel="noopener noreferrer"
          className="px-3 py-2 rounded-md border border-white/10 hover:border-[#F5B84B]/50 text-xs text-center transition-colors"
        >
          X
        </a>
        <a
          href={`https://www.linkedin.com/sharing/share-offsite/?url=${encodeURIComponent(url)}`}
          target="_blank"
          rel="noopener noreferrer"
          className="px-3 py-2 rounded-md border border-white/10 hover:border-[#F5B84B]/50 text-xs text-center transition-colors"
        >
          LinkedIn
        </a>
        <a
          href={`https://wa.me/?text=${encodeURIComponent(`I've been using Ominvo for Google review management — thought you might find it useful: ${url}`)}`}
          target="_blank"
          rel="noopener noreferrer"
          className="px-3 py-2 rounded-md border border-white/10 hover:border-[#F5B84B]/50 text-xs text-center transition-colors"
        >
          WhatsApp
        </a>
        <button
          type="button"
          onClick={copyLink}
          className="px-3 py-2 rounded-md border border-white/10 hover:border-[#F5B84B]/50 text-xs text-center transition-colors"
        >
          Copy
        </button>
      </div>
    </div>
  )
}
