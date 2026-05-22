'use client'

import { useEffect, useState } from 'react'

const KEYFRAMES = `
  @keyframes driftUp {
    0%   { transform: translateY(0px) translateX(0px); }
    25%  { transform: translateY(-18px) translateX(6px); }
    50%  { transform: translateY(-32px) translateX(-4px); }
    75%  { transform: translateY(-18px) translateX(8px); }
    100% { transform: translateY(0px) translateX(0px); }
  }
  @keyframes driftDown {
    0%   { transform: translateY(0px) translateX(0px); }
    25%  { transform: translateY(16px) translateX(-8px); }
    50%  { transform: translateY(28px) translateX(4px); }
    75%  { transform: translateY(14px) translateX(-6px); }
    100% { transform: translateY(0px) translateX(0px); }
  }
  @keyframes driftLeft {
    0%   { transform: translateX(0px) translateY(0px); }
    25%  { transform: translateX(-14px) translateY(-6px); }
    50%  { transform: translateX(-24px) translateY(4px); }
    75%  { transform: translateX(-12px) translateY(-4px); }
    100% { transform: translateX(0px) translateY(0px); }
  }
  @keyframes driftRight {
    0%   { transform: translateX(0px) translateY(0px); }
    25%  { transform: translateX(14px) translateY(6px); }
    50%  { transform: translateX(22px) translateY(-4px); }
    75%  { transform: translateX(10px) translateY(4px); }
    100% { transform: translateX(0px) translateY(0px); }
  }
  @keyframes driftDiagTL {
    0%   { transform: translate(0px, 0px); }
    50%  { transform: translate(-16px, -20px); }
    100% { transform: translate(0px, 0px); }
  }
  @keyframes driftDiagBR {
    0%   { transform: translate(0px, 0px); }
    50%  { transform: translate(18px, 22px); }
    100% { transform: translate(0px, 0px); }
  }
`

const reviews = [
  {
    stars: 5, name: 'Jennifer M.', location: 'Austin, TX',
    text: "Best salon in Austin. Sarah always knows exactly what I want.",
    animation: 'driftUp', duration: '18s', delay: '0s',
    top: '12%', left: '5%', opacity: 0.18,
  },
  {
    stars: 5, name: 'Marcus R.', location: 'Chicago, IL',
    text: "Food is incredible. The pasta here beats anywhere I've been.",
    animation: 'driftDown', duration: '22s', delay: '2s',
    top: '20%', left: '72%', opacity: 0.15,
  },
  {
    stars: 5, name: 'Ashley K.', location: 'Phoenix, AZ',
    text: "Coach Tyler pushes you just right. Down 15lbs in 8 weeks!",
    animation: 'driftLeft', duration: '20s', delay: '4s',
    top: '65%', left: '8%', opacity: 0.14,
  },
  {
    stars: 5, name: 'Robert H.', location: 'Denver, CO',
    text: "Painless experience, kind staff. Best dentist in Denver.",
    animation: 'driftRight', duration: '25s', delay: '1s',
    top: '70%', left: '68%', opacity: 0.16,
  },
  {
    stars: 4, name: 'Nicole P.', location: 'New York, NY',
    text: "Great atmosphere and cocktails. Coming back this Friday.",
    animation: 'driftDiagTL', duration: '19s', delay: '3s',
    top: '8%', left: '38%', opacity: 0.13,
  },
  {
    stars: 5, name: 'Diego S.', location: 'Miami, FL',
    text: "Always packed but worth the wait. The tacos are legendary.",
    animation: 'driftDiagBR', duration: '24s', delay: '5s',
    top: '55%', left: '82%', opacity: 0.14,
  },
  {
    stars: 5, name: 'Samantha W.', location: 'Los Angeles, CA',
    text: "My hair has never looked this good. Book months in advance!",
    animation: 'driftUp', duration: '21s', delay: '6s',
    top: '78%', left: '35%', opacity: 0.15,
  },
  {
    stars: 4, name: 'Tom B.', location: 'Seattle, WA',
    text: "Amazing massage, super clean. Great prices for the area.",
    animation: 'driftDown', duration: '17s', delay: '3s',
    top: '40%', left: '88%', opacity: 0.13,
  },
]

export default function FloatingReviews() {
  const [mounted, setMounted] = useState(false)

  useEffect(() => {
    setMounted(true)
  }, [])

  if (!mounted) return null

  return (
    <>
      <style dangerouslySetInnerHTML={{ __html: KEYFRAMES }} />
      <div
        aria-hidden="true"
        className="hidden md:block"
        style={{
          position: 'absolute',
          inset: 0,
          overflow: 'hidden',
          zIndex: 0,
          pointerEvents: 'none',
        }}
      >
        {reviews.map((review, i) => (
          <div
            key={i}
            style={{
              position: 'absolute',
              top: review.top,
              left: review.left,
              opacity: review.opacity,
              pointerEvents: 'none',
              animation: `${review.animation} ${review.duration} ease-in-out ${review.delay} infinite`,
              zIndex: 0,
              maxWidth: '200px',
            }}
          >
            <div style={{
              background: 'rgba(255,255,255,0.04)',
              border: '1px solid rgba(255,255,255,0.08)',
              borderRadius: '12px',
              padding: '10px 14px',
              backdropFilter: 'blur(4px)',
            }}>
              <div style={{
                color: '#F5B84B',
                fontSize: '11px',
                marginBottom: '5px',
                letterSpacing: '1px',
              }}>
                {'★'.repeat(review.stars)}{'☆'.repeat(5 - review.stars)}
              </div>
              <p style={{
                color: 'rgba(255,255,255,0.75)',
                fontSize: '11px',
                lineHeight: '1.5',
                margin: '0 0 6px',
                fontStyle: 'italic',
              }}>
                &ldquo;{review.text}&rdquo;
              </p>
              <div style={{
                fontSize: '10px',
                color: 'rgba(255,255,255,0.35)',
              }}>
                {review.name} · {review.location}
              </div>
            </div>
          </div>
        ))}
      </div>
    </>
  )
}
