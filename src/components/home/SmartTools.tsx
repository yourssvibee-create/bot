export default function SmartTools() {
  return (
    <section className="bg-[#080808] py-16 px-4 sm:px-6 md:px-12">
      <div className="max-w-6xl mx-auto">

        <div className="text-center mb-14">
          <h2 className="font-serif text-4xl md:text-5xl text-white font-bold leading-tight">
            Coupled with{' '}
            <em className="italic text-[#F5B84B]">smart</em>
            {' '}tools
          </h2>
          <p className="text-gray-400 text-lg mt-4 max-w-xl mx-auto">
            Complete any review task in under 4 minutes.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-5">

          {/* CARD 1: SMART FILTERING */}
          <div className="group cursor-default">
            <div
              className="bg-[#111111] border border-white/[0.07] rounded-2xl overflow-hidden h-[240px] p-5 flex flex-col gap-3"
              style={{ background: 'linear-gradient(135deg, rgba(59,130,246,0.08) 0%, transparent 60%), #111111' }}
            >
              <div className="flex items-center justify-between mb-2">
                <span className="text-gray-500 text-[10px] uppercase tracking-wider">REVIEWS</span>
                <div className="flex items-center gap-1">
                  <span className="w-1.5 h-1.5 rounded-full bg-green-400 animate-pulse" />
                  <span className="text-green-400 text-[10px]">47 total</span>
                </div>
              </div>

              <div className="flex flex-wrap gap-2 mb-3">
                <span className="px-3 py-1 rounded-full text-[10px] font-medium border bg-white text-black border-white">
                  All
                </span>
                <span className="px-3 py-1 rounded-full text-[10px] font-medium border border-white/[0.15] text-gray-400">
                  Needs reply · 3
                </span>
                <span className="px-3 py-1 rounded-full text-[10px] font-medium border border-white/[0.15] text-gray-400">
                  Replied · 44
                </span>
                <span className="px-3 py-1 rounded-full text-[10px] font-medium border border-white/[0.15] text-gray-400">
                  1–3 ★ · 5
                </span>
              </div>

              <div className="flex flex-col gap-2">
                <div className="flex items-center justify-between bg-white/[0.03] rounded-lg px-3 py-2">
                  <div className="flex items-center gap-2">
                    <span className="text-[#F5B84B] text-[10px]">★★★★★</span>
                    <span className="text-gray-400 text-[10px]">Sarah M.</span>
                  </div>
                  <span className="text-[10px] px-2 py-0.5 rounded-full bg-green-500/10 text-green-400 border border-green-500/20">
                    Replied
                  </span>
                </div>
                <div className="flex items-center justify-between bg-white/[0.03] rounded-lg px-3 py-2">
                  <div className="flex items-center gap-2">
                    <span className="text-[#F5B84B] text-[10px]">★★★</span>
                    <span className="text-gray-400 text-[10px]">Mike K.</span>
                  </div>
                  <span className="text-[10px] px-2 py-0.5 rounded-full bg-[#F5B84B]/10 text-[#F5B84B] border border-[#F5B84B]/20">
                    2h left
                  </span>
                </div>
                <div className="flex items-center justify-between bg-white/[0.03] rounded-lg px-3 py-2">
                  <div className="flex items-center gap-2">
                    <span className="text-[#F5B84B] text-[10px]">★★★★</span>
                    <span className="text-gray-400 text-[10px]">Jenny P.</span>
                  </div>
                  <span className="text-[10px] px-2 py-0.5 rounded-full bg-white/5 text-gray-400 border border-white/10">
                    Reply now
                  </span>
                </div>
              </div>
            </div>
            <div className="mt-4">
              <p className="text-blue-400 text-xs uppercase tracking-[0.12em] mb-1">SMART FILTERS</p>
              <h3 className="font-serif text-lg text-white mb-2">See exactly what needs your attention.</h3>
              <p className="text-gray-400 text-sm leading-relaxed">
                Filter by star rating, reply status, or platform. Your most urgent reviews are always front and centre.
              </p>
            </div>
          </div>

          {/* CARD 2: ANALYTICS */}
          <div className="group cursor-default">
            <div
              className="bg-[#111111] border border-white/[0.07] rounded-2xl overflow-hidden h-[240px] p-5 flex flex-col"
              style={{ background: 'linear-gradient(135deg, rgba(245,184,75,0.08) 0%, transparent 60%), #111111' }}
            >
              <p className="text-gray-500 text-[10px] uppercase tracking-wider mb-3">REPLY RATE · 30 DAYS</p>

              <div className="mb-4">
                <div className="flex items-baseline">
                  <span className="font-serif text-4xl text-[#F5B84B] font-bold">92%</span>
                  <span className="text-gray-500 text-xs ml-2">reply rate</span>
                </div>
                <div className="flex items-center gap-2 mt-1">
                  <span className="text-green-400 text-xs">↑ 38%</span>
                  <span className="text-gray-600 text-xs">vs. industry avg of 23%</span>
                </div>
              </div>

              <div className="flex items-end gap-2 h-16 mt-auto">
                <div className="flex flex-col items-center gap-1 h-full justify-end">
                  <div className="w-10 bg-white/10 rounded-sm" style={{ height: '30%' }} />
                  <span className="text-gray-600 text-[9px]">Jan</span>
                </div>
                <div className="flex flex-col items-center gap-1 h-full justify-end">
                  <div className="w-10 bg-white/20 rounded-sm" style={{ height: '55%' }} />
                  <span className="text-gray-600 text-[9px]">Feb</span>
                </div>
                <div className="flex flex-col items-center gap-1 h-full justify-end">
                  <div className="w-10 bg-[#F5B84B]/70 rounded-sm" style={{ height: '92%' }} />
                  <span className="text-[#F5B84B] text-[9px]">Now</span>
                </div>
              </div>
            </div>
            <div className="mt-4">
              <p className="text-[#F5B84B] text-xs uppercase tracking-[0.12em] mb-1">ANALYTICS</p>
              <h3 className="font-serif text-lg text-white mb-2">Get real-time insights on every review.</h3>
              <p className="text-gray-400 text-sm leading-relaxed">
                Track your response rate, rating trend, and reply speed every day. Know exactly where you rank in your category.
              </p>
            </div>
          </div>

          {/* CARD 3: ALERT PREFERENCES */}
          <div className="group cursor-default">
            <div
              className="bg-[#111111] border border-white/[0.07] rounded-2xl overflow-hidden h-[240px] p-5 flex flex-col gap-3"
              style={{ background: 'linear-gradient(135deg, rgba(168,85,247,0.08) 0%, transparent 60%), #111111' }}
            >
              <p className="text-gray-500 text-[10px] uppercase tracking-wider mb-3">ALERT SETTINGS</p>

              <div className="flex flex-col gap-3">
                <div className="flex items-center justify-between py-2 border-b border-white/5">
                  <span className="text-gray-300 text-xs">All new reviews</span>
                  <div className="w-9 h-5 rounded-full bg-[#F5B84B] relative shrink-0">
                    <div className="w-3.5 h-3.5 rounded-full bg-black absolute right-0.5 top-0.5" />
                  </div>
                </div>
                <div className="flex items-center justify-between py-2 border-b border-white/5">
                  <span className="text-gray-400 text-xs">1–3 star alerts only</span>
                  <div className="w-9 h-5 rounded-full bg-white/10 relative shrink-0">
                    <div className="w-3.5 h-3.5 rounded-full bg-white/40 absolute left-0.5 top-0.5" />
                  </div>
                </div>
                <div className="flex items-center justify-between py-2 border-b border-white/5">
                  <span className="text-gray-400 text-xs">Email alerts</span>
                  <span className="text-green-400 text-xs font-semibold">Active</span>
                </div>
                <div className="flex items-center justify-between py-2">
                  <span className="text-gray-600 text-xs">SMS alerts</span>
                  <div className="flex items-center gap-1">
                    <span className="bg-[#F5B84B]/10 text-[#F5B84B] text-[9px] px-2 py-0.5 rounded-full border border-[#F5B84B]/20">
                      GigaChad
                    </span>
                  </div>
                </div>
              </div>

              <p className="text-gray-600 text-[10px] mt-auto">Alerts sent in under 60 seconds</p>
            </div>
            <div className="mt-4">
              <p className="text-purple-400 text-xs uppercase tracking-[0.12em] mb-1">ALERT CONTROL</p>
              <h3 className="font-serif text-lg text-white mb-2">Alerts on your terms.</h3>
              <p className="text-gray-400 text-sm leading-relaxed">
                Choose exactly when you get notified — every review, only negatives, or anything in between. Your inbox stays clean.
              </p>
            </div>
          </div>

        </div>
      </div>
    </section>
  );
}
