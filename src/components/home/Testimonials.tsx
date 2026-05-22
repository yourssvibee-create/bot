'use client';

// PLACEHOLDER TESTIMONIALS
// Replace ALL quotes, names, businesses
// with real customer testimonials before
// public launch (August 2026).

import { useState, useEffect } from 'react';

const testimonials = [
  {
    initials: 'MK',
    avatarBg: 'bg-gradient-to-br from-rose-700 to-pink-900',
    name: 'Maria K.',
    business: 'Glamour Salon',
    location: 'Miami, FL',
    badgeBorder: 'border-rose-500/30',
    badgeText: 'text-rose-400',
    badge: 'Salon',
    metric: '4.4★',
    metricLabel: '6 wks to improve',
    quote:
      "Before Ominvo I was opening Google Maps every morning to check for new reviews. Now I wake up and they're already replied to. My rating climbed from 4.1 to 4.4 in six weeks.",
    attribution: '— Maria K. · Glamour Salon, Miami FL',
  },
  {
    initials: 'JT',
    avatarBg: 'bg-gradient-to-br from-amber-700 to-orange-900',
    name: 'James T.',
    business: 'The Burger Lab',
    location: 'Austin, TX',
    badgeBorder: 'border-amber-500/30',
    badgeText: 'text-amber-400',
    badge: 'Restaurant',
    metric: '< 4 min',
    metricLabel: 'reply time',
    quote:
      'I watched a competitor turn a furious 1-star customer into a loyal regular just by replying fast and professionally. Ominvo does it in minutes. Genuinely changed how I run the place.',
    attribution: '— James T. · The Burger Lab, Austin TX',
  },
  {
    initials: 'PR',
    avatarBg: 'bg-gradient-to-br from-blue-700 to-indigo-900',
    name: 'Priya R.',
    business: 'FitPulse Gym',
    location: 'New York, NY',
    badgeBorder: 'border-blue-500/30',
    badgeText: 'text-blue-400',
    badge: 'Gym',
    metric: '28 min',
    metricLabel: 'saved daily',
    quote:
      "We get reviews constantly — 80 members, always something. I used to spend 30 minutes every morning on replies. Now it's under 2 minutes. The AI writes exactly how I would.",
    attribution: '— Priya R. · FitPulse Gym, New York NY',
  },
  {
    initials: 'SL',
    avatarBg: 'bg-gradient-to-br from-emerald-700 to-green-900',
    name: 'Dr. Sarah L.',
    business: 'Bright Smile Dental',
    location: 'Chicago, IL',
    badgeBorder: 'border-emerald-500/30',
    badgeText: 'text-emerald-400',
    badge: 'Dental',
    metric: '4.8★',
    metricLabel: 'current rating',
    quote:
      'In dentistry one badly handled review can cost you 20 patients. Ominvo helps me respond professionally every time — even when the review is completely unfair. Worth every cent.',
    attribution: '— Dr. Sarah L. · Bright Smile Dental, Chicago IL',
  },
];

export default function Testimonials() {
  const [activeIndex, setActiveIndex] = useState(0);

  useEffect(() => {
    const id = setInterval(() => {
      setActiveIndex(i => (i + 1) % 4);
    }, 4000);
    return () => clearInterval(id);
  }, []);

  return (
    <section className="bg-[#0f0f0f] py-16 px-4 sm:px-6 md:px-12 border-t border-b border-[#F5B84B]/15">
      <div className="max-w-5xl mx-auto">
        <p className="text-center text-xs uppercase tracking-[0.15em] text-gray-500 mb-3">
          WHAT BUSINESSES SAY
        </p>
        <h2 className="font-serif text-center text-3xl md:text-4xl text-white mb-2">
          Real owners. Real results.
        </h2>
        <p className="text-center text-gray-600 text-xs mb-12">
          * Placeholder testimonials — real customer stories added July 2026
        </p>

        <div className="relative">
          <div className="overflow-hidden">
            <div
              className="flex transition-transform duration-700 ease-in-out"
              style={{ transform: `translateX(-${activeIndex * 100}%)` }}
            >
              {testimonials.map((t, i) => (
                <div key={i} className="w-full flex-shrink-0 px-2 md:px-8">
                  <div className="bg-[#161616] border border-white/10 rounded-2xl p-6 md:p-10">
                    <div className="flex items-start justify-between mb-6 gap-4">
                      <div className="flex items-center gap-4">
                        <div
                          className={`w-12 h-12 rounded-full flex items-center justify-center text-lg font-bold text-white ${t.avatarBg}`}
                        >
                          {t.initials}
                        </div>
                        <div>
                          <p className="text-white font-semibold text-sm">{t.name}</p>
                          <p className="text-gray-400 text-xs mt-0.5">{t.business}</p>
                          <p className="text-gray-600 text-xs mt-0.5">{t.location}</p>
                        </div>
                      </div>
                      <div className="text-right">
                        <p className="text-[#F5B84B] text-sm">★★★★★</p>
                        <span
                          className={`text-xs px-2 py-0.5 rounded-full border mt-1 inline-block ${t.badgeBorder} ${t.badgeText}`}
                        >
                          {t.badge}
                        </span>
                      </div>
                    </div>

                    <p className="text-[#F5B84B]/20 font-serif text-6xl leading-none mb-2">&ldquo;</p>
                    <p className="text-gray-300 text-sm md:text-base leading-relaxed italic mb-6">
                      {t.quote}
                    </p>

                    <div className="border-t border-white/5 pt-4 flex items-center gap-6">
                      <div>
                        <span className="text-[#F5B84B] font-bold text-lg font-serif">{t.metric}</span>
                        <span className="text-gray-500 text-xs ml-1">{t.metricLabel}</span>
                      </div>
                    </div>
                    <p className="text-gray-600 text-xs mt-3">{t.attribution}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <button
            className="hidden md:flex absolute left-0 top-1/2 -translate-y-1/2 w-9 h-9 rounded-full bg-white/5 border border-white/10 items-center justify-center text-gray-400 hover:text-white hover:bg-white/10 cursor-pointer"
            onClick={() => setActiveIndex(i => (i - 1 + 4) % 4)}
            aria-label="Previous testimonial"
          >
            ←
          </button>

          <button
            className="hidden md:flex absolute right-0 top-1/2 -translate-y-1/2 w-9 h-9 rounded-full bg-white/5 border border-white/10 items-center justify-center text-gray-400 hover:text-white hover:bg-white/10 cursor-pointer"
            onClick={() => setActiveIndex(i => (i + 1) % 4)}
            aria-label="Next testimonial"
          >
            →
          </button>
        </div>

        <div className="flex justify-center gap-3 mt-8">
          {[0, 1, 2, 3].map(i => (
            <button
              key={i}
              onClick={() => setActiveIndex(i)}
              className={`rounded-full transition-all duration-300 ${
                i === activeIndex ? 'w-8 h-2 bg-[#F5B84B]' : 'w-2 h-2 bg-white/20'
              }`}
              aria-label={`Go to testimonial ${i + 1}`}
            />
          ))}
        </div>
      </div>
    </section>
  );
}
