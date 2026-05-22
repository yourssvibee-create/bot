export default function ProductShowcase() {
  return (
    <section className="bg-[#0A0A0A] py-16 px-4 sm:px-6 md:px-12">
      <div className="max-w-6xl mx-auto">

        <div className="text-center mb-16">
          <h2 className="font-serif text-4xl md:text-5xl text-white font-bold leading-tight">
            Built for the way{' '}
            <em className="italic not-italic font-bold text-[#F5B84B]">owners</em>
            {' '}actually work.
          </h2>
          <p className="font-sans text-gray-400 text-lg mt-4 max-w-2xl mx-auto">
            No complex setup. No learning curve. From new review to posted reply in under 4 minutes.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">

          {/* CARD 1: INSTANT ALERTS */}
          <div>
            <div
              className="rounded-2xl overflow-hidden h-[320px] md:h-[380px] relative border border-white/[0.08]"
              style={{ background: 'linear-gradient(160deg, rgba(59,130,246,0.12) 0%, #111111 50%)' }}
            >
              <div className="flex flex-col items-center justify-center p-6 h-full">
                <div className="w-full max-w-[260px] mx-auto bg-[#1a1a1a] border border-white/10 rounded-xl overflow-hidden shadow-2xl">
                  <div className="bg-[#0f1419] px-4 py-3 flex items-center gap-2 border-b border-white/5">
                    <div className="w-6 h-6 rounded-full bg-[#F5B84B] text-black text-xs font-bold flex items-center justify-center shrink-0">
                      O
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="text-white text-xs font-medium">alerts@ominvo.com</p>
                      <p className="text-gray-500 text-[10px]">To: you@yourbusiness.com</p>
                    </div>
                    <div className="w-2 h-2 rounded-full bg-green-400 animate-pulse ml-auto shrink-0" />
                  </div>
                  <div className="px-4 py-4">
                    <p className="text-white text-xs font-semibold mb-3">⭐⭐⭐ New review — reply within 4hrs</p>
                    <div className="bg-white/5 rounded-lg p-3 mb-3">
                      <p className="text-[#F5B84B] text-xs mb-1">★★★</p>
                      <p className="text-gray-400 text-[10px] mb-1">Mike K. — just now on Google</p>
                      <p className="text-gray-300 text-[10px] italic leading-relaxed">
                        &ldquo;Waited 30 minutes past my appointment time. Really disappointed...&rdquo;
                      </p>
                    </div>
                    <div className="w-full bg-white text-black text-xs font-bold py-2 rounded-lg text-center">
                      Reply Now →
                    </div>
                    <p className="text-gray-600 text-[10px] text-center mt-3">
                      Ominvo • Sent in under 60 seconds
                    </p>
                  </div>
                </div>
              </div>
            </div>
            <div className="mt-5">
              <p className="text-xs uppercase tracking-[0.15em] text-blue-400 mb-2">INSTANT ALERTS</p>
              <h3 className="font-serif text-xl text-white mb-2">Know before your customers do.</h3>
              <p className="text-gray-400 text-sm leading-relaxed">
                Every new review triggers an instant email with the full text, star rating, and a direct reply link. Never miss a review again.
              </p>
            </div>
          </div>

          {/* CARD 2: AI REPLY DRAFT */}
          <div>
            <div
              className="rounded-2xl overflow-hidden h-[320px] md:h-[380px] relative border border-white/[0.08]"
              style={{ background: 'linear-gradient(160deg, rgba(139,92,246,0.12) 0%, #111111 50%)' }}
            >
              <div className="flex flex-col justify-center p-6 h-full gap-3">
                <div className="bg-[#1a1a1a] border border-white/[0.08] rounded-xl p-3">
                  <div className="flex justify-between mb-2">
                    <span className="text-[#F5B84B] text-xs">★★★</span>
                    <span className="text-gray-500 text-[10px]">Mike K.</span>
                  </div>
                  <p className="text-gray-400 text-[10px] italic leading-relaxed">
                    &ldquo;Waited 30 mins past my appointment. Won&apos;t be back.&rdquo;
                  </p>
                </div>
                <div className="text-center">
                  <span className="text-purple-400 text-sm">↓ AI analysing...</span>
                </div>
                <div className="bg-[#1e1232] border border-purple-500/20 rounded-xl p-3">
                  <div className="flex items-center gap-2 mb-2">
                    <span className="text-purple-400 text-xs">⚡</span>
                    <span className="text-purple-300 text-[10px] font-semibold">AI Draft — 9 seconds</span>
                  </div>
                  <p className="text-gray-200 text-[10px] leading-relaxed">
                    &ldquo;Hi Mike, we sincerely apologise for the wait — this is not the experience we want for you. We have reviewed our scheduling...&rdquo;
                  </p>
                </div>
                <div className="flex gap-2 mt-1">
                  <div className="flex-1 bg-white text-black text-[10px] font-bold py-2 rounded-lg text-center">
                    Post Reply
                  </div>
                  <div className="flex-1 border border-white/[0.15] text-gray-400 text-[10px] py-2 rounded-lg text-center">
                    Edit First
                  </div>
                </div>
              </div>
            </div>
            <div className="mt-5">
              <p className="text-xs uppercase tracking-[0.15em] text-purple-400 mb-2">AI REPLIES</p>
              <h3 className="font-serif text-xl text-white mb-2">Replies that sound like you.</h3>
              <p className="text-gray-400 text-sm leading-relaxed">
                Claude AI reads the full review context and drafts a personalised reply in your voice — not a generic template. Post in one click or edit in seconds.
              </p>
            </div>
          </div>

          {/* CARD 3: ANALYTICS DASHBOARD */}
          <div>
            <div
              className="rounded-2xl overflow-hidden h-[320px] md:h-[380px] relative border border-white/[0.08]"
              style={{ background: 'linear-gradient(160deg, rgba(245,184,75,0.10) 0%, #111111 50%)' }}
            >
              <div className="flex flex-col p-5 h-full justify-between">
                <div>
                  <div className="flex justify-between items-center mb-4">
                    <span className="text-gray-500 text-[10px] uppercase tracking-wider">YOUR DASHBOARD</span>
                    <div className="flex items-center gap-1">
                      <span className="w-1.5 h-1.5 rounded-full bg-green-400 animate-pulse" />
                      <span className="text-green-400 text-[10px]">Live</span>
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-2 mb-4">
                    <div className="bg-white/5 rounded-lg px-3 py-2">
                      <p className="text-[#F5B84B] text-sm font-bold">47</p>
                      <p className="text-gray-500 text-[10px] mt-0.5">Total reviews</p>
                    </div>
                    <div className="bg-white/5 rounded-lg px-3 py-2">
                      <p className="text-[#F5B84B] text-sm font-bold">4.3★</p>
                      <p className="text-gray-500 text-[10px] mt-0.5">Avg rating</p>
                    </div>
                    <div className="bg-white/5 rounded-lg px-3 py-2">
                      <p className="text-[#F5B84B] text-sm font-bold">92%</p>
                      <p className="text-gray-500 text-[10px] mt-0.5">Reply rate</p>
                    </div>
                    <div className="bg-white/5 rounded-lg px-3 py-2">
                      <p className="text-[#F5B84B] text-sm font-bold">&lt; 2h</p>
                      <p className="text-gray-500 text-[10px] mt-0.5">Avg response</p>
                    </div>
                  </div>
                </div>
                <div className="flex-1">
                  <p className="text-gray-500 text-[10px] mb-2">30-day rating trend</p>
                  <svg
                    width="100%"
                    height="80"
                    viewBox="0 0 260 80"
                    style={{ display: 'block' }}
                  >
                    <line x1="0" y1="20" x2="260" y2="20" stroke="rgba(255,255,255,0.04)" strokeWidth="1" />
                    <line x1="0" y1="40" x2="260" y2="40" stroke="rgba(255,255,255,0.04)" strokeWidth="1" />
                    <line x1="0" y1="60" x2="260" y2="60" stroke="rgba(255,255,255,0.04)" strokeWidth="1" />
                    <path
                      d="M0,68 C40,62 80,54 120,44 S180,28 220,18 L260,14 L260,80 L0,80 Z"
                      fill="rgba(245,184,75,0.08)"
                    />
                    <path
                      d="M0,68 C40,62 80,54 120,44 S180,28 220,18 L260,14"
                      fill="none"
                      stroke="#F5B84B"
                      strokeWidth="2"
                      strokeLinecap="round"
                    />
                    <circle cx="260" cy="14" r="3" fill="#F5B84B" />
                    <text x="0" y="78" fill="rgba(156,163,175,0.6)" fontSize="9">Day 1</text>
                    <text x="180" y="78" fill="rgba(156,163,175,0.6)" fontSize="9">4.1★ → 4.3★</text>
                    <text x="230" y="78" fill="rgba(156,163,175,0.6)" fontSize="9">Day 30</text>
                  </svg>
                </div>
              </div>
            </div>
            <div className="mt-5">
              <p className="text-xs uppercase tracking-[0.15em] text-[#F5B84B] mb-2">ANALYTICS</p>
              <h3 className="font-serif text-xl text-white mb-2">Watch your rating climb.</h3>
              <p className="text-gray-400 text-sm leading-relaxed">
                Your dashboard tracks reply rate, rating trend, and response time in real time. See exactly where you stand and what to do next.
              </p>
            </div>
          </div>

        </div>
      </div>
    </section>
  );
}
