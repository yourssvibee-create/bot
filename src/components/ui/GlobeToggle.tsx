'use client'

import { useState, useEffect, useRef } from 'react'

interface GlobeToggleProps {
  value: 'monthly' | 'annual'
  onChange: (value: 'monthly' | 'annual') => void
}

interface Particle {
  id: number
  sx: string
  dx: string
  dy: string
  rot: string
  size: number
  dur: number
  delay: number
}

let _pid = 0

export default function GlobeToggle({ value, onChange }: GlobeToggleProps) {
  const [rotation, setRotation] = useState(0)
  const [particles, setParticles] = useState<Particle[]>([])
  const cleanupTimer = useRef<ReturnType<typeof setTimeout> | null>(null)

  useEffect(() => {
    if (document.getElementById('globe-toggle-kf')) return
    const s = document.createElement('style')
    s.id = 'globe-toggle-kf'
    s.textContent = `
      @keyframes gp {
        from { transform: translate(var(--sx), 0); opacity: 1; }
        to   { transform: translate(var(--dx), var(--dy)) rotate(var(--rot)); opacity: 0; }
      }
      @keyframes badge-rise {
        from { opacity: 0; transform: translateY(4px); }
        to   { opacity: 1; transform: translateY(0); }
      }
    `
    document.head.appendChild(s)
  }, [])

  useEffect(() => () => { if (cleanupTimer.current) clearTimeout(cleanupTimer.current) }, [])

  function handleClick(next: 'monthly' | 'annual') {
    if (next === value) return
    setRotation(r => r + 540)
    const ps: Particle[] = Array.from({ length: 16 }, (_, i) => {
      const a = (i / 16) * Math.PI * 2
      const d = 16 + Math.random() * 22
      return {
        id: ++_pid,
        sx: `${((Math.random() - 0.5) * 14).toFixed(1)}px`,
        dx: `${(Math.cos(a) * d).toFixed(1)}px`,
        dy: `${(-Math.abs(Math.sin(a) * d) - 6 - Math.random() * 14).toFixed(1)}px`,
        rot: `${Math.round(Math.random() * 360)}deg`,
        size: 3 + Math.floor(Math.random() * 3),
        dur: 500 + Math.floor(Math.random() * 200),
        delay: Math.floor(Math.random() * 80),
      }
    })
    setParticles(ps)
    if (cleanupTimer.current) clearTimeout(cleanupTimer.current)
    cleanupTimer.current = setTimeout(() => setParticles([]), 1000)
    onChange(next)
  }

  const tx = value === 'annual' ? 58 : -58
  const isAnnual = value === 'annual'

  const labelStyle = (active: boolean): React.CSSProperties => ({
    background: 'none',
    border: 'none',
    padding: 0,
    cursor: 'pointer',
    fontSize: 24,
    fontWeight: 600,
    lineHeight: 1,
    color: active ? '#ffffff' : 'rgba(255,255,255,0.35)',
    transition: 'color 300ms ease',
    userSelect: 'none',
  })

  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 8 }}>
      {/* Toggle row */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 16, position: 'relative' }}>

        <button onClick={() => handleClick('monthly')} style={labelStyle(!isAnnual)}>
          Monthly
        </button>

        {/* Zero-width anchor — globe floats absolutely, takes no flex space */}
        <div style={{ position: 'relative', width: 0, height: 20, flexShrink: 0 }}>
          {/* Globe — translation layer */}
          <div style={{
            position: 'absolute',
            left: -10,
            top: 0,
            width: 20,
            height: 20,
            transform: `translateX(${tx}px)`,
            transition: 'transform 600ms cubic-bezier(0.34,1.18,0.64,1)',
          }}>
          {/* Globe — rotation + drop-shadow layer */}
          <div style={{
            width: '100%',
            height: '100%',
            transform: `rotate(${rotation}deg)`,
            transition: 'transform 600ms cubic-bezier(0.34,1.18,0.64,1)',
            filter: 'drop-shadow(0 4px 8px rgba(0,0,0,0.4))',
            position: 'relative',
          }}>
            {/* Ocean base — overflow hidden clips SVG to circle */}
            <div style={{
              position: 'absolute',
              top: 0, right: 0, bottom: 0, left: 0,
              borderRadius: '50%',
              background: 'radial-gradient(circle at 32% 28%, #2a5a82 0%, #0d2340 55%, #04101f 100%)',
              overflow: 'hidden',
            }}>
              <svg
                viewBox="0 0 20 20"
                xmlns="http://www.w3.org/2000/svg"
                style={{ position: 'absolute', top: 0, left: 0, width: '100%', height: '100%' }}
              >
                {/* Latitude lines */}
                <ellipse cx="10" cy="6.5" rx="9" ry="2.2" fill="none" stroke="rgba(100,180,255,0.18)" strokeWidth="0.35" />
                <ellipse cx="10" cy="10"   rx="9.5" ry="1.2" fill="none" stroke="rgba(100,180,255,0.18)" strokeWidth="0.35" />
                <ellipse cx="10" cy="13.5" rx="9" ry="2.2" fill="none" stroke="rgba(100,180,255,0.18)" strokeWidth="0.35" />
                {/* Longitude lines */}
                <ellipse cx="10" cy="10" rx="2.8" ry="9.4" fill="none" stroke="rgba(100,180,255,0.14)" strokeWidth="0.35" />
                <ellipse cx="10" cy="10" rx="7.0" ry="9.4" fill="none" stroke="rgba(100,180,255,0.11)" strokeWidth="0.35" />
                {/* Continent blobs */}
                <path d="M4.5 4.5 Q6.5 3.5 7.5 5.5 Q8.5 7.5 6.5 8.5 Q4.5 8.5 4 6.5 Z"            fill="rgba(34,120,60,0.75)" />
                <path d="M11 3.5 Q13 3 14 5 Q14.8 7 13.2 8 Q11.5 8.5 10.8 6.8 Q10.5 5 11 3.5 Z"   fill="rgba(34,120,60,0.70)" />
                <path d="M12 10 Q14 9.5 15 11.5 Q15.3 13.2 13.8 14 Q12.2 14.5 11.5 12.8 Q11 11.2 12 10 Z" fill="rgba(34,120,60,0.65)" />
                <path d="M5.5 11 Q7 10.5 7.5 12 Q8 13.5 6.5 14 Q5 14.5 4.8 13 Z"                   fill="rgba(34,120,60,0.60)" />
              </svg>
            </div>

            {/* Specular highlight */}
            <div style={{
              position: 'absolute',
              top: 0, right: 0, bottom: 0, left: 0,
              borderRadius: '50%',
              background: 'radial-gradient(circle at 30% 22%, rgba(255,255,255,0.85) 0%, rgba(255,255,255,0) 55%)',
              pointerEvents: 'none',
            }} />

            {/* Rim shadow */}
            <div style={{
              position: 'absolute',
              top: 0, right: 0, bottom: 0, left: 0,
              borderRadius: '50%',
              background: 'radial-gradient(circle at 50% 50%, transparent 54%, rgba(0,0,0,0.5) 100%)',
              pointerEvents: 'none',
            }} />
          </div>

          {/* Gold dust particles */}
          {particles.map(p => (
            <div
              key={p.id}
              style={{
                position: 'absolute',
                left: '50%',
                top: '50%',
                width: p.size,
                height: p.size,
                marginLeft: -(p.size / 2),
                marginTop: -(p.size / 2),
                borderRadius: '50%',
                backgroundColor: '#F5B84B',
                pointerEvents: 'none',
                animation: `gp ${p.dur}ms ease-out ${p.delay}ms both`,
                '--sx': p.sx,
                '--dx': p.dx,
                '--dy': p.dy,
                '--rot': p.rot,
              } as React.CSSProperties}
            />
          ))}
          </div>
        </div>

        <button onClick={() => handleClick('annual')} style={labelStyle(isAnnual)}>
          Annual
        </button>

      </div>

      {/* Save 20% badge */}
      {isAnnual && (
        <div style={{
          backgroundColor: '#F5B84B',
          color: '#3b2607',
          fontSize: 11,
          fontWeight: 700,
          borderRadius: 999,
          padding: '2px 10px',
          animation: 'badge-rise 350ms ease both',
        }}>
          Save 20%
        </div>
      )}
    </div>
  )
}
