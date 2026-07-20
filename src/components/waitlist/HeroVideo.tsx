'use client'

import { useState } from 'react'
import { Play } from 'lucide-react'

export default function HeroVideo() {
  const [playing, setPlaying] = useState(false)

  return (
    <div className="relative w-full max-w-[400px] mx-auto aspect-[9/16] rounded-2xl overflow-hidden bg-black/40 border border-white/10 shadow-2xl">
      {!playing ? (
        <button
          type="button"
          onClick={() => setPlaying(true)}
          className="group absolute inset-0 w-full h-full cursor-pointer"
          aria-label="Play video"
        >
          <img src="/video/hero-60s-poster.jpg" alt="" className="w-full h-full object-cover" loading="eager" />
          <div className="absolute inset-0 flex items-center justify-center bg-black/20 group-hover:bg-black/10 transition-colors">
            <div className="w-20 h-20 rounded-full bg-[#F5B84B] flex items-center justify-center shadow-2xl group-hover:scale-110 transition-transform">
              <Play className="w-8 h-8 text-black ml-1" fill="currentColor" />
            </div>
          </div>
        </button>
      ) : (
        <video src="/video/hero-60s.mp4" poster="/video/hero-60s-poster.jpg" controls autoPlay playsInline className="w-full h-full object-cover" />
      )}
    </div>
  )
}
