'use client';

import { useEffect, useRef, useState } from 'react';

const bars = [
  { label: 'Restaurants', pct: 60,  value: '3.2 days',  color: 'bg-white/20' },
  { label: 'Hair salons',  pct: 77,  value: '4.1 days',  color: 'bg-white/20' },
  { label: 'Gyms',         pct: 100, value: '5.3 days',  color: 'bg-white/20' },
  { label: 'Dentists',     pct: 85,  value: '4.5 days',  color: 'bg-white/20' },
  { label: 'With Ominvo',  pct: 3,   value: '< 4 hours', color: 'bg-[#F5B84B]' },
];

const statCards = [
  {
    number: '97%',
    label: 'of customers read reviews before visiting a local business',
    source: 'BrightLocal, 2024',
  },
  {
    number: '63%',
    label: 'of 1–3 star reviews never receive a reply from the owner',
    source: 'ReviewTrackers, 2024',
  },
  {
    number: '41%',
    label: 'more likely to return if the owner responds to their review',
    source: 'Harvard Business Review',
  },
  {
    number: '35%',
    label: 'more revenue earned by businesses that actively respond to reviews',
    source: 'Womply Research',
  },
];

const donutLegend = [
  { color: 'bg-red-500',    label: 'Go to a competitor',  pct: '45%' },
  { color: 'bg-orange-400', label: "Don't visit at all",  pct: '28%' },
  { color: 'bg-yellow-500', label: 'Visit but spend less', pct: '17%' },
  { color: 'bg-white/30',   label: 'Still visit normally', pct: '10%' },
];

export default function MarketStats() {
  const sectionRef = useRef<HTMLElement>(null);
  const [animated, setAnimated] = useState(false);

  // Trigger on scroll into view
  useEffect(() => {
    const el = sectionRef.current;
    if (!el) return;
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setAnimated(true);
          observer.disconnect();
        }
      },
      { threshold: 0.2 }
    );
    observer.observe(el);
    return () => observer.disconnect();
  }, []);

  // Init Chart.js donut when visible
  useEffect(() => {
    if (!animated) return;
    const canvas = document.getElementById('donutChart') as HTMLCanvasElement | null;
    if (!canvas || canvas.dataset.initialized) return;
    canvas.dataset.initialized = 'true';

    const script = document.createElement('script');
    script.src = 'https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js';
    script.onload = () => {
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const ChartJS = (window as any).Chart;
      new ChartJS(canvas, {
        type: 'doughnut',
        data: {
          labels: ["Go to competitor", "Don't visit", 'Visit, spend less', 'Visit normally'],
          datasets: [{
            data: [45, 28, 17, 10],
            backgroundColor: [
              'rgba(239,68,68,0.85)',
              'rgba(251,146,60,0.85)',
              'rgba(234,179,8,0.85)',
              'rgba(255,255,255,0.2)',
            ],
            borderColor: '#0A0A0A',
            borderWidth: 3,
            hoverOffset: 8,
          }],
        },
        options: {
          responsive: false,
          cutout: '68%',
          plugins: {
            legend: { display: false },
            tooltip: {
              callbacks: {
                // eslint-disable-next-line @typescript-eslint/no-explicit-any
                label: (ctx: any) => ` ${ctx.label}: ${ctx.raw}%`,
              },
            },
          },
          animation: { animateRotate: true, duration: 1200 },
        },
      });
    };
    document.head.appendChild(script);
  }, [animated]);

  return (
    <section ref={sectionRef} className="bg-[#0A0A0A] py-24 px-4 sm:px-6 md:px-12">
      <div className="max-w-6xl mx-auto">
        <div className="border-l-2 border-[#F5B84B]/20 pl-8 md:pl-12">
          <p className="text-xs tracking-[0.2em] uppercase text-gray-500">
            THE MARKET REALITY
          </p>
          <h2 className="font-serif text-4xl text-white mt-4 mb-6 max-w-2xl">
            Your competitors are winning. Not because they&apos;re better. Because they reply faster.
          </h2>
          <p className="text-gray-400 text-lg mb-16 max-w-2xl">
            97% of customers read reviews before visiting a local business. Most reviews go unanswered for days.
          </p>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-16">
            {/* LEFT: Bar chart */}
            <div>
              <p className="text-white font-semibold text-base mb-2">
                Average days before a review gets a reply
              </p>
              <p className="text-gray-600 text-xs mb-8">
                Source: BrightLocal Local Consumer Review Survey 2024
              </p>
              <div className="space-y-4">
                {bars.map((bar, i) => {
                  const delay = bar.label === 'With Ominvo'
                    ? `${bars.length * 150 + 300}ms`
                    : `${i * 150}ms`;
                  return (
                    <div key={bar.label} className="flex items-center gap-3">
                      <span className="text-gray-400 text-sm w-28 shrink-0">{bar.label}</span>
                      <div className="flex-1 bg-white/5 rounded-full h-8 relative overflow-hidden">
                        <div
                          className={`h-full rounded-full absolute left-0 top-0 ${bar.color}`}
                          style={{
                            width: animated ? `${bar.pct}%` : '0%',
                            transition: animated ? `width 1s ease ${delay}` : 'none',
                          }}
                        />
                      </div>
                      <span
                        className={`text-sm font-semibold ml-1 shrink-0 ${bar.label === 'With Ominvo' ? 'text-[#F5B84B]' : 'text-gray-300'}`}
                      >
                        {bar.value}
                      </span>
                    </div>
                  );
                })}
              </div>
              <p className="text-gray-600 text-xs mt-4">
                * Industry averages based on analysis of 50,000+ Google Business Profile responses
              </p>
            </div>

            {/* RIGHT: Stat cards */}
            <div>
              <div className="grid grid-cols-2 gap-4">
                {statCards.map((card, i) => (
                  <div
                    key={card.number}
                    className="bg-[#1a1a1a] border border-white/[0.14] rounded-2xl p-6"
                    style={{
                      animation: animated ? `fadeInUp 0.5s ease ${i * 100}ms forwards` : 'none',
                      animationDelay: `${i * 100}ms`,
                      opacity: animated ? undefined : 0,
                    }}
                  >
                    <p className="font-serif text-4xl text-[#F5B84B] font-bold">{card.number}</p>
                    <p className="text-gray-400 text-sm mt-2 leading-relaxed">{card.label}</p>
                    <p className="text-gray-600 text-xs mt-3">{card.source}</p>
                  </div>
                ))}
              </div>

              {/* Highlight quote */}
              <div className="bg-[#1e1a0f] border border-[#F5B84B]/30 rounded-2xl p-5 mt-4">
                <p className="font-serif text-6xl text-[#F5B84B]/30 leading-none">&ldquo;</p>
                <p className="text-white text-sm leading-relaxed mt-2">
                  Responding to a negative review publicly turns a dissatisfied customer into a brand advocate 45% of the time — if the response arrives within 24 hours.
                </p>
                <p className="text-gray-500 text-xs mt-3">
                  — Google My Business Official Research, 2023
                </p>
              </div>
            </div>
          </div>

          {/* DONUT CHART SECTION */}
          <div className="mt-16 grid grid-cols-1 md:grid-cols-2 gap-12 items-center">
            {/* Left: text + legend */}
            <div>
              <h3 className="font-serif text-3xl text-white mb-4">
                What happens after an unanswered review?
              </h3>
              <p className="text-gray-400 text-sm mb-8 leading-relaxed">
                When a business owner doesn&apos;t reply, customers don&apos;t just forget about it.
              </p>
              <div className="flex flex-col gap-3">
                {donutLegend.map((item) => (
                  <div key={item.label} className="flex items-center gap-3">
                    <span className={`w-3 h-3 rounded-full shrink-0 ${item.color}`} />
                    <span className="text-gray-300 text-sm">{item.label}</span>
                    <span className="text-white font-semibold ml-auto">{item.pct}</span>
                  </div>
                ))}
              </div>
              <p className="text-gray-600 text-xs mt-6">
                Source: BrightLocal Consumer Behavior Study, 2024
              </p>
            </div>

            {/* Right: canvas */}
            <div className="relative flex items-center justify-center h-64 w-64 mx-auto">
              <canvas id="donutChart" width="256" height="256" />
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
