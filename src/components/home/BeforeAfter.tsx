export default function BeforeAfter() {
  return (
    <section className="bg-[#0A0A0A] py-24 px-4 sm:px-6 md:px-12">
      <div className="max-w-6xl mx-auto">
        <p className="text-xs tracking-[0.2em] uppercase text-gray-500">
          THE TRANSFORMATION
        </p>
        <h2 className="font-serif text-4xl text-white mt-4 mb-4">
          What changes when you use Ominvo.
        </h2>
        <p className="text-gray-400 mb-16">
          Same business. Same customers. Completely different outcome.
        </p>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          {/* BEFORE */}
          <div>
            <div className="bg-white/5 border border-white/10 rounded-t-2xl px-6 py-4 flex items-center gap-3">
              <span className="w-3 h-3 rounded-full bg-red-500/70 shrink-0" />
              <span className="text-white/60 font-semibold text-sm uppercase tracking-wider">
                Before Ominvo
              </span>
            </div>
            <div className="bg-white/[0.02] border border-white/10 border-t-0 rounded-b-2xl p-6">
              {/* Event 1 */}
              <div className="flex gap-4 items-start mb-6">
                <div className="w-20 shrink-0">
                  <p className="text-gray-600 text-xs">Mon 9:04am</p>
                </div>
                <div>
                  <p className="text-white/70 text-sm font-medium">Customer leaves 2-star review</p>
                  <p className="text-gray-600 text-xs mt-1">Mentions slow service and rude staff</p>
                </div>
              </div>

              {/* Event 2 — highlighted */}
              <div className="flex gap-4 items-start mb-6 bg-red-500/5 border border-red-500/10 rounded-xl px-4 py-3">
                <div className="w-20 shrink-0">
                  <p className="text-gray-600 text-xs">Mon → Thu</p>
                  <p className="text-gray-500 text-base mt-1">⏱</p>
                </div>
                <div>
                  <p className="text-white/70 text-sm font-medium">3 days pass</p>
                  <p className="text-gray-600 text-xs mt-1">You never see it — no alerts set up</p>
                </div>
              </div>

              {/* Event 3 */}
              <div className="flex gap-4 items-start mb-6">
                <div className="w-20 shrink-0">
                  <p className="text-gray-600 text-xs">Thu 2:11pm</p>
                </div>
                <div>
                  <p className="text-white/70 text-sm font-medium">You finally discover the review</p>
                  <p className="text-gray-600 text-xs mt-1">While manually scrolling Google — by accident</p>
                </div>
              </div>

              {/* Event 4 */}
              <div className="flex gap-4 items-start mb-6">
                <div className="w-20 shrink-0">
                  <p className="text-gray-600 text-xs">Fri 11:30am</p>
                </div>
                <div>
                  <p className="text-white/70 text-sm font-medium">20 minutes writing a generic reply</p>
                  <p className="text-gray-600 text-xs mt-1 italic">
                    &ldquo;Sorry for your experience. We value your feedback.&rdquo;
                  </p>
                </div>
              </div>

              {/* Event 5 */}
              <div className="flex gap-4 items-start">
                <div className="w-20 shrink-0">
                  <p className="text-gray-600 text-xs">Outcome</p>
                </div>
                <div>
                  <p className="text-red-400 text-sm font-medium">Rating drops 4.2★ → 4.0★</p>
                  <p className="text-gray-600 text-xs mt-1">Customer already left a second complaint on Facebook</p>
                </div>
              </div>
            </div>
          </div>

          {/* AFTER */}
          <div>
            <div className="bg-[#F5B84B]/10 border border-[#F5B84B]/20 rounded-t-2xl px-6 py-4 flex items-center gap-3">
              <span className="w-3 h-3 rounded-full bg-[#F5B84B] animate-pulse shrink-0" />
              <span className="text-[#F5B84B] font-semibold text-sm uppercase tracking-wider">
                With Ominvo
              </span>
            </div>
            <div className="bg-[#F5B84B]/[0.02] border border-[#F5B84B]/10 border-t-0 rounded-b-2xl p-6">
              {/* Event 1 */}
              <div className="flex gap-4 items-start mb-6">
                <div className="w-20 shrink-0">
                  <p className="text-gray-600 text-xs">Mon 9:04am</p>
                </div>
                <div>
                  <p className="text-white/70 text-sm font-medium">Customer leaves 2-star review</p>
                  <p className="text-gray-600 text-xs mt-1">Ominvo detects it within 60 seconds</p>
                </div>
              </div>

              {/* Event 2 — highlighted */}
              <div className="flex gap-4 items-start mb-6 bg-[#F5B84B]/5 border border-[#F5B84B]/10 rounded-xl px-4 py-3">
                <div className="w-20 shrink-0">
                  <p className="text-gray-600 text-xs">Mon 9:04am</p>
                </div>
                <div>
                  <p className="text-white/70 text-sm font-medium">You receive an instant email alert</p>
                  <p className="text-gray-600 text-xs mt-1">Full review text, star rating, Google link — all in one email</p>
                </div>
              </div>

              {/* Event 3 */}
              <div className="flex gap-4 items-start mb-6">
                <div className="w-20 shrink-0">
                  <p className="text-gray-600 text-xs">Mon 9:06am</p>
                </div>
                <div>
                  <p className="text-white/70 text-sm font-medium">AI draft ready in 10 seconds</p>
                  <p className="text-gray-400 text-xs mt-1 italic">
                    &ldquo;Hi Mike, we sincerely apologise for the wait — this isn&apos;t the experience we want for you...&rdquo;
                  </p>
                </div>
              </div>

              {/* Event 4 */}
              <div className="flex gap-4 items-start mb-6">
                <div className="w-20 shrink-0">
                  <p className="text-green-400 text-xs">Mon 9:07am</p>
                </div>
                <div>
                  <p className="text-white/70 text-sm font-medium">Reply posted with one click</p>
                  <p className="text-gray-600 text-xs mt-1">3 minutes total. Customer notified by Google.</p>
                </div>
              </div>

              {/* Event 5 */}
              <div className="flex gap-4 items-start">
                <div className="w-20 shrink-0">
                  <p className="text-gray-600 text-xs">Outcome</p>
                </div>
                <div>
                  <p className="text-[#F5B84B] text-sm font-medium">Rating climbs 4.0★ → 4.3★</p>
                  <p className="text-gray-600 text-xs mt-1">Customer updates review to 4 stars after seeing your response</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div className="mt-12 text-center">
          <p className="text-gray-500 text-sm">The same review. A completely different story.</p>
          <p className="text-white font-semibold mt-2">Ominvo costs less than one lost customer.</p>
        </div>
      </div>
    </section>
  );
}
