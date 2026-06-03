'use client'

import { useState, useEffect, useRef } from 'react'

export default function AuthSunEffect() {
  const ray1Ref = useRef<SVGGElement>(null)
  const ray2Ref = useRef<SVGGElement>(null)
  const motesRef = useRef<HTMLDivElement>(null)
  const [isMobile, setIsMobile] = useState(false)

  useEffect(() => {
    const check = () => setIsMobile(window.innerWidth < 768)
    check()
    window.addEventListener('resize', check)
    return () => window.removeEventListener('resize', check)
  }, [])

  useEffect(() => {
    const rayCount = isMobile ? 16 : 24
    const moteCount = isMobile ? 20 : 40

    if (ray1Ref.current) {
      while (ray1Ref.current.firstChild) ray1Ref.current.removeChild(ray1Ref.current.firstChild)
      for (let i = 0; i < rayCount; i++) {
        const angle = (360 / rayCount) * i
        const w = i % 3 === 0 ? 3 : 1.4
        const len = i % 2 === 0 ? 880 : 700
        const r = document.createElementNS('http://www.w3.org/2000/svg', 'rect')
        r.setAttribute('x', '0')
        r.setAttribute('y', String(-w / 2))
        r.setAttribute('width', String(len))
        r.setAttribute('height', String(w))
        r.setAttribute('fill', 'url(#authRayGrad)')
        r.setAttribute('transform', `rotate(${angle})`)
        ray1Ref.current.appendChild(r)
      }
    }

    if (ray2Ref.current) {
      while (ray2Ref.current.firstChild) ray2Ref.current.removeChild(ray2Ref.current.firstChild)
      for (let i = 0; i < rayCount; i++) {
        const angle = (360 / rayCount) * i + (360 / rayCount) / 2
        const r = document.createElementNS('http://www.w3.org/2000/svg', 'rect')
        r.setAttribute('x', '0')
        r.setAttribute('y', '-0.4')
        r.setAttribute('width', '820')
        r.setAttribute('height', '0.8')
        r.setAttribute('fill', 'url(#authRayGrad)')
        r.setAttribute('transform', `rotate(${angle})`)
        ray2Ref.current.appendChild(r)
      }
    }

    if (motesRef.current) {
      while (motesRef.current.firstChild) motesRef.current.removeChild(motesRef.current.firstChild)
      for (let i = 0; i < moteCount; i++) {
        const m = document.createElement('div')
        const sz = 1 + Math.random() * 2
        const dur = 6 + Math.random() * 10
        m.style.position = 'absolute'
        m.style.borderRadius = '50%'
        m.style.background = '#F5B84B'
        m.style.boxShadow = '0 0 4px #F5B84B'
        m.style.width = sz + 'px'
        m.style.height = sz + 'px'
        m.style.left = (Math.random() * 100) + '%'
        m.style.top = (30 + Math.random() * 60) + '%'
        m.style.animationName = 'ominvoMoteDrift'
        m.style.animationDuration = dur + 's'
        m.style.animationDelay = (-Math.random() * dur) + 's'
        m.style.animationTimingFunction = 'linear'
        m.style.animationIterationCount = 'infinite'
        m.style.opacity = String(0.3 + Math.random() * 0.5)
        motesRef.current.appendChild(m)
      }
    }
  }, [isMobile])

  const svgSize = isMobile ? '1200px' : '1800px'
  const svgViewBox = isMobile ? '0 0 1200 1200' : '0 0 1800 1800'
  const svgTranslate = isMobile ? 'translate(600 600)' : 'translate(900 900)'

  return (
    <div
      aria-hidden="true"
      className="pointer-events-none absolute inset-0 overflow-hidden"
      style={{ zIndex: 0 }}
    >
      <style>{`
        @keyframes ominvoSunPulse {
          0%, 100% { opacity: 1; transform: translate(-50%, -50%) scale(1); }
          50%       { opacity: 0.85; transform: translate(-50%, -50%) scale(1.04); }
        }
        @keyframes ominvoRaySpin1 {
          from { transform: translate(-50%, -50%) rotate(0deg); }
          to   { transform: translate(-50%, -50%) rotate(360deg); }
        }
        @keyframes ominvoRaySpin2 {
          from { transform: translate(-50%, -50%) rotate(0deg); }
          to   { transform: translate(-50%, -50%) rotate(-360deg); }
        }
        @keyframes ominvoMoteDrift {
          0%   { opacity: 0;   transform: translateY(0)      translateX(0);   }
          10%  { opacity: 0.8; }
          90%  { opacity: 0.8; }
          100% { opacity: 0;   transform: translateY(-200px) translateX(20px);}
        }
      `}</style>

      {/* Outer glow — large pulsing radial */}
      <div style={{
        position: 'absolute',
        left: '50%',
        top: 'calc(100% + 600px)',
        width: isMobile ? '800px' : '1400px',
        height: isMobile ? '800px' : '1400px',
        background: 'radial-gradient(circle, rgba(245,184,75,0.28) 0%, rgba(245,184,75,0.12) 22%, rgba(245,184,75,0.05) 38%, transparent 60%)',
        animation: 'ominvoSunPulse 8s ease-in-out infinite',
      }} />

      {/* Core glow — medium soft blur */}
      <div style={{
        position: 'absolute',
        left: '50%',
        top: 'calc(100% + 600px)',
        width: isMobile ? '200px' : '340px',
        height: isMobile ? '200px' : '340px',
        transform: 'translate(-50%, -50%)',
        borderRadius: '50%',
        background: 'radial-gradient(circle at 50% 45%, rgba(255,240,180,0.88) 0%, rgba(245,184,75,0.55) 25%, rgba(210,155,45,0.25) 50%, transparent 75%)',
        filter: 'blur(2px)',
      }} />

      {/* Rays layer 1 — slow clockwise spin */}
      <svg
        viewBox={svgViewBox}
        aria-hidden="true"
        style={{
          position: 'absolute',
          left: '50%',
          top: 'calc(100% + 600px)',
          width: svgSize,
          height: svgSize,
          animation: 'ominvoRaySpin1 90s linear infinite',
          opacity: 0.45,
        }}
      >
        <defs>
          <linearGradient id="authRayGrad" x1="0" x2="1" y1="0" y2="0">
            <stop offset="0%"   stopColor="#F5B84B" stopOpacity="0" />
            <stop offset="50%"  stopColor="#F5B84B" stopOpacity="0.65" />
            <stop offset="100%" stopColor="#F5B84B" stopOpacity="0" />
          </linearGradient>
        </defs>
        <g transform={svgTranslate} ref={ray1Ref} />
      </svg>

      {/* Rays layer 2 — slower counter-clockwise spin */}
      <svg
        viewBox={svgViewBox}
        aria-hidden="true"
        style={{
          position: 'absolute',
          left: '50%',
          top: 'calc(100% + 600px)',
          width: svgSize,
          height: svgSize,
          animation: 'ominvoRaySpin2 140s linear infinite',
          opacity: 0.28,
        }}
      >
        <use href="#authRayGrad" />
        <g transform={svgTranslate} ref={ray2Ref} />
      </svg>

      {/* Sun disc — the bright center circle */}
      <div style={{
        position: 'absolute',
        left: '50%',
        top: 'calc(100% + 600px)',
        width: isMobile ? '70px' : '110px',
        height: isMobile ? '70px' : '110px',
        transform: 'translate(-50%, -50%)',
        borderRadius: '50%',
        background: 'radial-gradient(circle at 42% 38%, #fffae0, #F5B84B 32%, #c07e10 66%, #7a4e06)',
        boxShadow: '0 0 70px rgba(245,184,75,0.65), 0 0 130px rgba(245,184,75,0.35)',
      }} />

      {/* Dust motes */}
      <div ref={motesRef} style={{ position: 'absolute', inset: 0 }} />
    </div>
  )
}
