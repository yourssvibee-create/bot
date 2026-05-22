'use client';

import { useEffect, useRef, useState } from 'react';
import { Star, Bell, Zap, Eye, Check } from 'lucide-react';
import type { LucideIcon } from 'lucide-react';

type Step = {
  icon: LucideIcon;
  number: string;
  title: string;
  sub: string;
  color: string;
  bg: string;
};

const steps: Step[] = [
  {
    icon: Star,
    number: '01',
    title: 'Review arrives',
    sub: 'Customer posts on Google',
    color: 'text-blue-400',
    bg: 'bg-blue-500/15 border-blue-500/30',
  },
  {
    icon: Bell,
    number: '02',
    title: 'Instant alert',
    sub: 'Email in under 60 seconds',
    color: 'text-amber-400',
    bg: 'bg-amber-500/15 border-amber-500/30',
  },
  {
    icon: Zap,
    number: '03',
    title: 'AI drafts reply',
    sub: 'Contextual, in your voice',
    color: 'text-purple-400',
    bg: 'bg-purple-500/15 border-purple-500/30',
  },
  {
    icon: Eye,
    number: '04',
    title: 'You review it',
    sub: 'Edit or post as-is',
    color: 'text-[#F5B84B]',
    bg: 'bg-[#F5B84B]/15 border-[#F5B84B]/30',
  },
  {
    icon: Check,
    number: '05',
    title: 'Reply posted',
    sub: 'Google rewards speed',
    color: 'text-green-400',
    bg: 'bg-green-500/15 border-green-500/30',
  },
];

const positions = ['0%', '25%', '50%', '75%', '100%'];

export default function ProductFlow() {
  const [activeStep, setActiveStep] = useState(0);
  const [dotLeft, setDotLeft] = useState('0%');
  const [transformStage, setTransformStage] = useState(0);
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const faceIntervalRef = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(() => {
    let step = 0;
    const tick = () => {
      step = (step + 1) % 5;
      setActiveStep(step);
      setDotLeft(positions[step]);
    };
    intervalRef.current = setInterval(tick, 1800);
    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current);
    };
  }, []);

  useEffect(() => {
    faceIntervalRef.current = setInterval(() => {
      setTransformStage(s => s === 0 ? 1 : 0);
    }, 2200);
    return () => {
      if (faceIntervalRef.current) clearInterval(faceIntervalRef.current);
    };
  }, []);

  return (
    <section id="how-it-works" className="bg-[#080812] py-16 px-4 sm:px-6 md:px-12">
      <div className="max-w-5xl mx-auto">
        <p className="text-center text-xs tracking-[0.2em] uppercase text-gray-500">
          HOW IT WORKS
        </p>
        <h2 className="font-serif text-4xl text-white mt-4 mb-4 text-center">
          From new review to perfect reply.
        </h2>
        <p className="text-gray-400 text-center mb-16">
          Average time: under 4 minutes. Watch it happen.
        </p>

        {/* Desktop track */}
        <div className="hidden md:block relative mx-auto max-w-4xl mb-16">
          {/* Step columns */}
          <div className="flex justify-between">
            {steps.map((step, i) => {
              const Icon = step.icon;
              const isActive = i === activeStep;
              const isCompleted = i < activeStep;
              const iconClass = isActive
                ? `${step.bg} ring-2 ring-[#F5B84B]/50 scale-110`
                : isCompleted
                  ? 'bg-white/10 border border-white/20'
                  : 'bg-white/5 border border-white/10';

              return (
                <div key={step.number} className="flex-1 text-center relative z-10">
                  <div
                    className={`w-14 h-14 rounded-full border mx-auto flex items-center justify-center mb-3 transition-all duration-500 ${iconClass}`}
                  >
                    <Icon size={22} className={isCompleted ? 'text-white/40' : step.color} />
                  </div>
                  <p className="text-[#F5B84B]/40 text-xs font-mono mt-2">{step.number}</p>
                  <p className="text-white text-sm font-semibold mt-1">{step.title}</p>
                  <p className="text-gray-500 text-xs mt-1 max-w-[110px] mx-auto leading-relaxed">{step.sub}</p>
                </div>
              );
            })}
          </div>

          {/* Horizontal track line */}
          <div
            className="absolute"
            style={{ left: '1.75rem', right: '1.75rem', top: '28px' }}
          >
            <div className="h-0.5 bg-white/10 w-full absolute top-0" />
            <div
              className="h-0.5 bg-[#F5B84B]/40 absolute top-0 left-0"
              style={{
                width: `${activeStep * 25}%`,
                transition: 'width 0.9s cubic-bezier(0.4,0,0.2,1)',
              }}
            />
            {/* Traveling dot */}
            <div
              className="absolute w-5 h-5 rounded-full bg-[#F5B84B] flex items-center justify-center"
              style={{
                left: dotLeft,
                top: '0',
                transform: 'translate(-50%, -50%)',
                transition: 'left 0.9s cubic-bezier(0.4,0,0.2,1)',
                boxShadow: '0 0 16px rgba(245,184,75,0.8), 0 0 32px rgba(245,184,75,0.4)',
              }}
            >
              <div className="w-2 h-2 rounded-full bg-white" />
            </div>
          </div>
        </div>

        {/* Mobile version */}
        <div className="md:hidden mb-16">
          <div className="relative pl-12">
            {/* Vertical track background */}
            <div className="absolute left-5 top-7 bottom-7 w-0.5 bg-white/10" />
            {/* Vertical track progress */}
            <div
              className="absolute left-5 top-7 w-0.5 bg-[#F5B84B]/40"
              style={{
                height: `${activeStep * 25}%`,
                transition: 'height 0.9s cubic-bezier(0.4,0,0.2,1)',
              }}
            />
            {/* Traveling dot — mobile */}
            <div
              className="absolute w-4 h-4 rounded-full bg-[#F5B84B] flex items-center justify-center"
              style={{
                left: '0.85rem',
                top: `${activeStep * 25}%`,
                transform: 'translate(-50%, 0)',
                transition: 'top 0.9s cubic-bezier(0.4,0,0.2,1)',
                boxShadow: '0 0 12px rgba(245,184,75,0.8)',
              }}
            >
              <div className="w-2 h-2 rounded-full bg-white" />
            </div>

            {steps.map((step, i) => {
              const Icon = step.icon;
              const isActive = i === activeStep;
              const isCompleted = i < activeStep;
              return (
                <div key={step.number} className="flex gap-4 items-start mb-8 last:mb-0">
                  <div
                    className={`w-10 h-10 rounded-full border flex items-center justify-center shrink-0 transition-all duration-500 ${
                      isActive
                        ? `${step.bg} ring-2 ring-[#F5B84B]/50`
                        : isCompleted
                          ? 'bg-white/10 border-white/20'
                          : 'bg-white/5 border-white/10'
                    }`}
                  >
                    <Icon size={18} className={isCompleted ? 'text-white/40' : step.color} />
                  </div>
                  <div className="pt-1">
                    <p className="text-[#F5B84B]/40 text-xs font-mono">{step.number}</p>
                    <p className="text-white text-sm font-semibold mt-0.5">{step.title}</p>
                    <p className="text-gray-500 text-xs mt-1">{step.sub}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Timing table */}
        <div className="max-w-2xl mx-auto mt-4">
          <p className="text-white font-semibold text-center mb-6">The timeline, in real numbers.</p>
          <div className="bg-white/5 border border-white/10 rounded-2xl divide-y divide-white/5">
            <div className="flex justify-between items-center px-6 py-4">
              <span className="text-gray-400 text-sm">Time for Ominvo to detect new review</span>
              <span className="text-white font-semibold text-sm whitespace-nowrap ml-4">&lt; 60 seconds</span>
            </div>
            <div className="flex justify-between items-center px-6 py-4">
              <span className="text-gray-400 text-sm">Time to generate AI draft reply</span>
              <span className="text-white font-semibold text-sm whitespace-nowrap ml-4">8–12 seconds</span>
            </div>
            <div className="flex justify-between items-center px-6 py-4">
              <span className="text-gray-400 text-sm">Total time, review to posted reply</span>
              <span className="text-white font-semibold text-sm whitespace-nowrap ml-4">Under 4 minutes</span>
            </div>
          </div>
          <p className="text-gray-600 text-xs text-center mt-3">
            vs. industry average of 3.8 days without a review management tool
          </p>
        </div>

        {/* Transformation section */}
        <div className="border-t border-white/5 mt-16 pt-16">
          <p className="text-center text-xs tracking-[0.2em] uppercase text-gray-500 mb-4">
            THE TRANSFORMATION
          </p>
          <h3 className="font-serif text-3xl text-white text-center mb-12">
            What changes when you reply fast.
          </h3>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 items-start">
            {/* Col 1: Without Ominvo */}
            <div className="space-y-4">
              <div className="bg-red-500/5 border border-red-500/20 rounded-2xl p-6">
                <p className="text-red-400 text-xs uppercase tracking-widest mb-4">Without Ominvo</p>
                <div className="space-y-3">
                  <div className="flex justify-between items-center">
                    <span className="text-gray-400 text-sm">Avg. reply time</span>
                    <span className="text-red-400 font-semibold text-sm">3.8 days</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-gray-400 text-sm">Reviews replied to</span>
                    <span className="text-red-400 font-semibold text-sm">23%</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-gray-400 text-sm">1–3★ left unanswered</span>
                    <span className="text-red-400 font-semibold text-sm">63%</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-gray-400 text-sm">Rating trend</span>
                    <span className="text-red-400 font-semibold text-sm">Declining</span>
                  </div>
                </div>
              </div>
              <div className="bg-white/5 border border-white/10 rounded-2xl p-5">
                <p className="text-white text-sm font-semibold mb-2">Why it matters</p>
                <p className="text-gray-400 text-xs leading-relaxed">
                  Every unanswered review is a public signal that you don&apos;t care. Prospective customers read it and leave.
                </p>
              </div>
            </div>

            {/* Col 2: Animated faces */}
            <div className="flex flex-col items-center">
              <div className="relative w-36 h-36 mb-6">
                {/* Sad face — stage 0 */}
                <div
                  className="absolute top-0 left-0 w-full flex flex-col items-center"
                  style={{
                    opacity: transformStage === 0 ? 1 : 0,
                    transform: transformStage === 0 ? 'scale(1)' : 'scale(0.85)',
                    transition: 'opacity 0.6s ease, transform 0.6s ease',
                  }}
                >
                  <svg width="144" height="144" viewBox="0 0 144 144">
                    <circle cx="72" cy="72" r="60" fill="rgba(239,68,68,0.12)" stroke="rgba(239,68,68,0.4)" strokeWidth="2"/>
                    {/* Eyes */}
                    <ellipse cx="52" cy="60" rx="5" ry="6" fill="rgba(239,68,68,0.8)"/>
                    <ellipse cx="92" cy="60" rx="5" ry="6" fill="rgba(239,68,68,0.8)"/>
                    {/* Frown */}
                    <path d="M52,92 Q72,80 92,92" fill="none" stroke="rgba(239,68,68,0.8)" strokeWidth="3" strokeLinecap="round"/>
                    {/* Tear */}
                    <ellipse cx="52" cy="72" rx="3" ry="5" fill="rgba(147,197,253,0.7)"/>
                  </svg>
                </div>

                {/* Happy face — stage 1 */}
                <div
                  className="absolute top-0 left-0 w-full flex flex-col items-center"
                  style={{
                    opacity: transformStage === 1 ? 1 : 0,
                    transform: transformStage === 1 ? 'scale(1)' : 'scale(0.85)',
                    transition: 'opacity 0.6s ease, transform 0.6s ease',
                  }}
                >
                  <svg width="144" height="144" viewBox="0 0 144 144">
                    <circle cx="72" cy="72" r="60" fill="rgba(34,197,94,0.12)" stroke="rgba(34,197,94,0.4)" strokeWidth="2"/>
                    {/* Eyes */}
                    <ellipse cx="52" cy="60" rx="5" ry="6" fill="rgba(34,197,94,0.9)"/>
                    <ellipse cx="92" cy="60" rx="5" ry="6" fill="rgba(34,197,94,0.9)"/>
                    {/* Smile */}
                    <path d="M52,80 Q72,96 92,80" fill="none" stroke="rgba(34,197,94,0.9)" strokeWidth="3" strokeLinecap="round"/>
                    {/* Star highlights */}
                    <text x="108" y="40" fill="rgba(245,184,75,0.8)" fontSize="14">★</text>
                    <text x="20" y="38" fill="rgba(245,184,75,0.6)" fontSize="10">★</text>
                  </svg>
                </div>
              </div>

              {/* Stage labels */}
              <div className="flex items-center gap-2 text-xs text-gray-500">
                <span className={transformStage === 0 ? 'text-red-400 font-semibold' : ''}>frustrated</span>
                <span className="text-white/20">→</span>
                <span className="text-gray-500">automated</span>
                <span className="text-white/20">→</span>
                <span className={transformStage === 1 ? 'text-green-400 font-semibold' : ''}>retained</span>
              </div>

              <p className="text-gray-600 text-xs text-center mt-4 max-w-[160px] leading-relaxed">
                Ominvo turns the moment of frustration into a moment of recovery.
              </p>
            </div>

            {/* Col 3: With Ominvo */}
            <div className="space-y-4">
              {/* SVG Donut — 87% */}
              <div className="bg-[#F5B84B]/5 border border-[#F5B84B]/20 rounded-2xl p-6 flex flex-col items-center">
                <p className="text-[#F5B84B] text-xs uppercase tracking-widest mb-4 self-start">With Ominvo</p>
                <svg width="120" height="120" viewBox="0 0 120 120">
                  {/* Track */}
                  <circle cx="60" cy="60" r="44" fill="none" stroke="rgba(255,255,255,0.05)" strokeWidth="18"/>
                  {/* Arc — 87% of circumference = 0.87 × 2π × 44 ≈ 240.5, total ≈ 276.5 */}
                  <circle
                    cx="60" cy="60" r="44"
                    fill="none"
                    stroke="#F5B84B"
                    strokeWidth="18"
                    strokeDasharray="240.5 276.5"
                    strokeDashoffset="0"
                    strokeLinecap="round"
                    transform="rotate(-90 60 60)"
                  />
                  <text x="60" y="56" textAnchor="middle" fill="white" fontSize="18" fontWeight="700">87%</text>
                  <text x="60" y="70" textAnchor="middle" fill="rgba(156,163,175,1)" fontSize="8">reply rate</text>
                </svg>
              </div>

              <div className="bg-white/5 border border-white/10 rounded-2xl p-5 space-y-3">
                <div className="flex justify-between items-center">
                  <span className="text-gray-400 text-sm">Rating improvement</span>
                  <span className="text-[#F5B84B] font-semibold text-sm">+0.2★</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-400 text-sm">Est. annual impact</span>
                  <span className="text-[#F5B84B] font-semibold text-sm">$360/year</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
