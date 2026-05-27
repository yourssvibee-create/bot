export default function Pricing() {
  return (
    <section className="bg-[#0A0A0A] py-16 px-4 sm:px-6 md:px-12">
      <div className="max-w-5xl mx-auto">
        <p className="text-center text-xs uppercase tracking-[0.15em] text-gray-500 mb-3">
          PRICING
        </p>
        <h2 className="font-serif text-center text-4xl text-white mb-3">
          Simple, honest pricing.
        </h2>
        <p className="text-center text-gray-400 mb-4">
          Start free. Upgrade when you&apos;re ready.
        </p>
        <p className="text-center text-[#F5B84B] text-xs mb-12">
          Save 33% with annual billing
        </p>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* NOOB */}
          <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-7">
            <div className="flex justify-between items-start mb-6">
              <div>
                <p className="text-white font-semibold text-lg mb-1">Noob</p>
                <p className="text-gray-500 text-xs">Forever free</p>
              </div>
              <span className="bg-white/10 text-gray-400 text-xs px-2 py-1 rounded-full">Free</span>
            </div>

            <div className="mb-6">
              <span className="text-4xl font-bold text-white font-serif">$0</span>
              <span className="text-gray-500 text-sm ml-1">/month</span>
            </div>

            <div className="border-t border-white/5 mb-6" />

            <ul className="space-y-3">
              {['10 reviews per month', '5 AI replies per month', 'Google reviews only', 'Basic dashboard'].map(f => (
                <li key={f} className="flex items-start gap-3">
                  <span className="text-gray-600 text-sm">✓</span>
                  <span className="text-gray-400 text-sm">{f}</span>
                </li>
              ))}
            </ul>

            <div className="mt-8">
              <a
                href="https://forms.gle/WqpgdK7TfBcNyCZ38"
                target="_blank"
                rel="noopener noreferrer"
                className="block w-full text-center border border-white/20 text-white rounded-full py-3 text-sm font-medium hover:bg-white/5 transition-colors"
              >
                Join waitlist
              </a>
            </div>
          </div>

          {/* CHAD */}
          <div className="bg-[#1a1508] border-2 border-[#F5B84B]/40 rounded-2xl p-7 relative">
            <span className="absolute -top-3 right-6 bg-[#F5B84B] text-black text-xs font-bold px-3 py-1 rounded-full">
              Most Popular
            </span>

            <div className="flex justify-between items-start mb-6">
              <div>
                <p className="text-white font-semibold text-lg mb-1">Chad</p>
                <p className="text-[#F5B84B]/70 text-xs">For growing businesses</p>
              </div>
              <span className="bg-[#F5B84B]/15 text-[#F5B84B] text-xs px-2 py-1 rounded-full">
                Beta Price
              </span>
            </div>

            <div className="mb-1">
              <span className="text-4xl font-bold text-[#F5B84B] font-serif">$30</span>
              <span className="text-gray-500 text-sm ml-1">/month</span>
            </div>
            <p className="text-gray-500 text-xs mb-6">or $240/year — save $120</p>

            <div className="border-t border-[#F5B84B]/15 mb-6" />

            <ul className="space-y-3">
              {[
                'Unlimited reviews',
                'Unlimited AI replies',
                'Google reviews (beta)',
                'Email alerts — instant',
                'Granular alert preferences',
                'Full analytics dashboard',
                'AI replies in your voice',
              ].map(f => (
                <li key={f} className="flex items-start gap-3">
                  <span className="text-[#F5B84B] text-sm">✓</span>
                  <span className="text-gray-300 text-sm">{f}</span>
                </li>
              ))}
            </ul>

            <div className="mt-8">
              <a
                href="https://forms.gle/WqpgdK7TfBcNyCZ38"
                target="_blank"
                rel="noopener noreferrer"
                className="block w-full text-center bg-[#F5B84B] text-black rounded-full py-3 text-sm font-bold hover:bg-[#e5a93b] transition-colors"
              >
                Join waitlist — Chad
              </a>
            </div>
          </div>

          {/* GIGACHAD */}
          <div className="bg-[#161616] border border-white/[0.08] rounded-2xl p-7 relative">
            <span className="absolute -top-3 right-6 bg-[#F5B84B]/10 border border-[#F5B84B]/30 text-[#F5B84B] text-xs font-semibold px-3 py-1 rounded-full">
              Full Power
            </span>
            <div className="flex justify-between items-start mb-6">
              <div>
                <p className="text-white font-semibold text-lg mb-1">GigaChad</p>
                <p className="text-gray-500 text-xs">Full automation</p>
              </div>
            </div>

            <div className="mb-6">
              <span className="text-4xl font-bold text-gray-400 font-serif">$99</span>
              <span className="text-gray-600 text-sm ml-1">/month</span>
            </div>

            <div className="border-t border-white/5 mb-6" />

            <ul className="space-y-3">
              {[
                'Everything in Chad',
                'Review generation (QR + SMS)',
                'One-tap mobile approval',
                'Competitor tracking',
                'Team accounts (3 seats)',
                'Monthly report card email',
                'AI tone learning',
              ].map(f => (
                <li key={f} className="flex items-start gap-3">
                  <span className="text-gray-600 text-sm">✓</span>
                  <span className="text-gray-600 text-sm">{f}</span>
                </li>
              ))}
            </ul>

            <div className="mt-8">
              <a
                href="https://forms.gle/WqpgdK7TfBcNyCZ38"
                target="_blank"
                rel="noopener noreferrer"
                className="block w-full py-3 text-center rounded-xl bg-[#F5B84B] text-black font-semibold text-sm hover:bg-[#F5B84B]/90 transition-colors"
              >
                Join Waitlist — GigaChad
              </a>
            </div>
          </div>
        </div>

        <p className="mt-10 text-center text-gray-600 text-xs">
          All plans include 14-day history. No setup fees. Cancel any time.
          <span className="text-gray-700 mx-2">·</span>
          Stripe payments. Secure checkout.
        </p>
      </div>
    </section>
  );
}
