'use client';

import { useState } from 'react';

const items = [
  {
    title: 'Powered by Google',
    body: "Ominvo connects directly to your Google Business Profile to monitor and manage reviews. We use Google's official OAuth system — your Google credentials never pass through our servers.",
  },
  {
    title: 'Stripe handles all payments',
    body: 'Every payment is processed by Stripe, a PCI Level 1 certified provider trusted by millions of businesses. Ominvo never sees, stores, or touches your card details.',
  },
  {
    title: 'Your data stays yours',
    body: 'We store your review data to power your dashboard and AI replies. We do not sell, share, or use your data for advertising. You can export or delete your data at any time.',
  },
  {
    title: 'No contracts. Cancel any time.',
    body: "All plans are month-to-month. When you cancel, you keep access until the end of your billing period — then it stops. No questions asked, no retention calls.",
  },
];

export default function TrustSection() {
  const [openIndex, setOpenIndex] = useState(0);

  return (
    <section className="bg-[#0A0A0A] py-16 px-4 sm:px-6 md:px-12">
      <div className="max-w-6xl mx-auto">

        <div className="text-center mb-14">
          <h2 className="font-serif text-4xl text-white font-bold">Built for trust.</h2>
          <p className="text-gray-400 text-lg mt-4 max-w-xl mx-auto">
            Your reviews, your data, your business. We just make it run smoothly.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-12 items-start">

          {/* LEFT: VISUAL DIAGRAM */}
          <div className="bg-[#111111] border border-white/[0.08] rounded-2xl p-8 h-full min-h-[320px] flex flex-col justify-center">
            <p className="text-gray-400 text-xs uppercase tracking-wider mb-8">HOW YOUR DATA FLOWS</p>
            <div className="flex flex-col items-center gap-0">

              {/* Node 1: Google */}
              <div className="flex flex-col items-center">
                <div className="w-12 h-12 rounded-full bg-blue-500/15 border border-blue-500/30 flex items-center justify-center">
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
                    <path d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" fill="#4285F4"/>
                    <path d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" fill="#34A853"/>
                    <path d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" fill="#FBBC05"/>
                    <path d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" fill="#EA4335"/>
                  </svg>
                </div>
                <p className="text-gray-400 text-xs mt-2">Google Business Profile</p>
                <p className="text-gray-600 text-[10px]">Source</p>
              </div>

              {/* Connector 1 */}
              <div className="flex flex-col items-center">
                <div className="w-px h-8 bg-gradient-to-b from-blue-500/30 to-[#F5B84B]/30 mx-auto" />
                <p className="text-gray-700 text-[9px] text-center my-1">monitored 24/7</p>
              </div>

              {/* Node 2: Ominvo */}
              <div className="flex flex-col items-center">
                <div className="w-14 h-14 rounded-full bg-[#F5B84B]/15 border-2 border-[#F5B84B]/40 flex items-center justify-center">
                  <span className="font-serif text-xl font-bold text-[#F5B84B]">O</span>
                </div>
                <p className="text-white text-xs font-semibold mt-2">Ominvo</p>
                <p className="text-gray-500 text-[10px]">AI processing</p>
              </div>

              {/* Connector 2 */}
              <div className="flex flex-col items-center">
                <div className="w-px h-8 bg-gradient-to-b from-[#F5B84B]/30 to-green-500/30 mx-auto" />
                <p className="text-gray-700 text-[9px] text-center my-1">encrypted delivery</p>
              </div>

              {/* Node 3: Inbox */}
              <div className="flex flex-col items-center">
                <div className="w-12 h-12 rounded-full bg-green-500/15 border border-green-500/30 flex items-center justify-center">
                  <span className="text-green-400 text-xl">🔔</span>
                </div>
                <p className="text-gray-400 text-xs mt-2">Your inbox</p>
                <p className="text-gray-600 text-[10px]">&lt; 60 seconds</p>
              </div>

              {/* Connector 3 */}
              <div className="flex flex-col items-center">
                <div className="w-px h-8 bg-gradient-to-b from-green-500/30 to-purple-500/30 mx-auto" />
                <p className="text-gray-700 text-[9px] text-center my-1">PCI-compliant</p>
              </div>

              {/* Node 4: Stripe */}
              <div className="flex flex-col items-center">
                <div className="w-12 h-12 rounded-full bg-purple-500/15 border border-purple-500/30 flex items-center justify-center">
                  <span className="text-purple-400 text-xl font-bold">S</span>
                </div>
                <p className="text-gray-400 text-xs mt-2">Stripe payments</p>
                <p className="text-gray-600 text-[10px]">We never see your card</p>
              </div>

            </div>
          </div>

          {/* RIGHT: ACCORDION */}
          <div className="flex flex-col divide-y divide-white/[0.06]">
            {items.map((item, i) => (
              <div
                key={i}
                className="py-5 cursor-pointer"
                onClick={() => setOpenIndex(openIndex === i ? -1 : i)}
              >
                <div className="flex justify-between items-center">
                  <span className={`font-semibold text-base transition-colors ${openIndex === i ? 'text-[#F5B84B]' : 'text-white'}`}>
                    {item.title}
                  </span>
                  <span className="text-gray-400 text-xl shrink-0 ml-4">
                    {openIndex === i ? '−' : '+'}
                  </span>
                </div>
                {openIndex === i && (
                  <p className="text-gray-400 text-sm leading-relaxed mt-3">{item.body}</p>
                )}
              </div>
            ))}
          </div>

        </div>
      </div>
    </section>
  );
}
