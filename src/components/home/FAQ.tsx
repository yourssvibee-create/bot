'use client';

import { useState } from 'react';

const faqs = [
  {
    q: 'What is Ominvo?',
    a: 'Ominvo is an AI-powered review management tool for single-location small businesses — salons, restaurants, gyms, dentists, and more. It monitors your Google Business Profile around the clock, sends you an instant email alert when a new review arrives, and drafts a personalised AI reply in your voice. You review it and post in one click.',
  },
  {
    q: 'Do I need a Google Business Profile?',
    a: 'Yes — Ominvo connects directly to your Google Business Profile to monitor and manage your reviews. Setting one up is free and takes about 10 minutes at business.google.com. If you already have one, you\'re ready to go.',
  },
  {
    q: 'How does the AI reply actually work?',
    a: 'When a new review arrives, Ominvo reads the full review text, understands whether it\'s a complaint, compliment, or question, and drafts a reply that sounds like you wrote it — not a generic template. It references specific details from the review. You can edit anything before posting, or post it as-is.',
  },
  {
    q: 'Is my data safe?',
    a: 'Yes. Ominvo uses Google\'s official OAuth system to connect to your Business Profile — your Google credentials never pass through our servers. All payments are processed by Stripe, a PCI Level 1 certified provider. We never see, store, or share your payment details. Your review data is used only to power your dashboard and AI replies.',
  },
  {
    q: 'Can I cancel my subscription at any time?',
    a: 'Absolutely. All plans are month-to-month with no contracts. When you cancel, you keep full access until the end of your current billing period — then it stops cleanly. No questions asked, no retention calls, no hidden fees.',
  },
];

export default function FAQ() {
  const [openIndex, setOpenIndex] = useState(0);

  return (
    <section className="bg-[#0A0A0A] py-16 px-4 sm:px-6 md:px-12">
      <div className="max-w-6xl mx-auto">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-16 items-start">

          {/* LEFT: Sticky heading + contact */}
          <div className="md:sticky md:top-24">
            <h2 className="font-serif text-4xl md:text-5xl text-white font-bold leading-tight mb-6">
              Frequently
              <br />
              asked questions.
            </h2>
            <p className="text-gray-400 text-base leading-relaxed mb-8">
              Don&apos;t see the answer you&apos;re looking for?
            </p>
            <div className="flex items-center gap-2">
              <a
                href="mailto:support@ominvo.com"
                className="text-[#F5B84B] hover:text-[#e5a93b] transition-colors text-sm font-medium underline underline-offset-4"
              >
                support@ominvo.com
              </a>
            </div>
            <div className="mt-8 hidden md:block">
              <div className="flex flex-col gap-3">
                <div className="flex items-center gap-2">
                  <span className="text-[#F5B84B] text-sm">✓</span>
                  <span className="text-gray-500 text-xs">No credit card required to start</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-[#F5B84B] text-sm">✓</span>
                  <span className="text-gray-500 text-xs">Cancel any time, no contracts</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-[#F5B84B] text-sm">✓</span>
                  <span className="text-gray-500 text-xs">More platforms coming soon</span>
                </div>
              </div>
            </div>
          </div>

          {/* RIGHT: Accordion */}
          <div className="flex flex-col divide-y divide-white/[0.07]">
            {faqs.map((faq, i) => (
              <div
                key={i}
                className="py-5 cursor-pointer"
                onClick={() => setOpenIndex(openIndex === i ? -1 : i)}
              >
                <div className="flex justify-between items-start gap-4">
                  <span
                    className={`font-semibold text-base transition-colors duration-200 pr-4 ${
                      openIndex === i ? 'text-[#F5B84B]' : 'text-white'
                    }`}
                  >
                    {faq.q}
                  </span>
                  <div
                    className={`flex-shrink-0 w-6 h-6 rounded-full border flex items-center justify-center text-sm transition-all ${
                      openIndex === i
                        ? 'border-[#F5B84B]/40 text-[#F5B84B]'
                        : 'border-white/20 text-gray-500'
                    }`}
                  >
                    {openIndex === i ? '−' : '+'}
                  </div>
                </div>
                {openIndex === i && (
                  <div className="mt-3 pb-1">
                    <p className="text-gray-400 text-sm leading-relaxed">{faq.a}</p>
                  </div>
                )}
              </div>
            ))}
          </div>

        </div>
      </div>
    </section>
  );
}
