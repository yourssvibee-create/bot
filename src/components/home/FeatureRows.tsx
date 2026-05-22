import { Bell, Zap, TrendingUp } from 'lucide-react';

export default function FeatureRows() {
  return (
    <section className="bg-[#0A0A0A] py-16 px-4 sm:px-6 md:px-12">
      <div className="max-w-6xl mx-auto space-y-6">

        {/* ROW 1: Visual LEFT, Text RIGHT */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-12 items-center w-full">
          {/* Visual */}
          <div className="bg-[#111111] border border-white/10 rounded-2xl p-6 min-h-[180px] md:h-72 flex flex-col justify-between">
            <div>
              <div className="flex justify-between items-center mb-4">
                <span className="text-gray-500 text-xs uppercase tracking-wider">LIVE DASHBOARD</span>
                <div className="flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-green-400 animate-pulse" />
                  <span className="text-green-400 text-xs">Monitoring</span>
                </div>
              </div>
              <div className="space-y-2">
                <div className="bg-white/5 rounded-lg p-3 flex justify-between items-center">
                  <div>
                    <p className="text-[#F5B84B] text-xs">★★★★★</p>
                    <p className="text-gray-400 text-xs mt-1">Sarah M.</p>
                  </div>
                  <span className="text-xs bg-green-500/10 text-green-400 border border-green-500/20 rounded-full px-2 py-0.5">
                    Replied
                  </span>
                </div>
                <div className="bg-white/5 rounded-lg p-3 flex justify-between items-center">
                  <div>
                    <p className="text-[#F5B84B] text-xs">★★★</p>
                    <p className="text-gray-400 text-xs mt-1">Mike K.</p>
                  </div>
                  <span className="text-xs text-[#F5B84B] bg-[#F5B84B]/10 border border-[#F5B84B]/20 rounded-full px-2 py-0.5">
                    2h 14m
                  </span>
                </div>
                <div className="bg-white/5 rounded-lg p-3 flex justify-between items-center">
                  <div>
                    <p className="text-[#F5B84B] text-xs">★★★★</p>
                    <p className="text-gray-400 text-xs mt-1">Jenny P.</p>
                  </div>
                  <span className="text-xs bg-white text-black rounded-full px-2 py-0.5 font-medium">
                    Reply
                  </span>
                </div>
              </div>
            </div>
            <div className="flex justify-between items-center mt-4">
              <span className="text-gray-600 text-xs">47 reviews this month</span>
              <span className="text-[#F5B84B] text-xs font-medium">↑ 8 new this week</span>
            </div>
          </div>

          {/* Text */}
          <div>
            <Bell size={28} className="text-[#F5B84B] mb-4" />
            <p className="text-xs uppercase tracking-widest text-gray-500 mb-3">ALWAYS ON</p>
            <h3 className="font-serif text-3xl text-white mb-4">
              Know about every review before your customers do.
            </h3>
            <p className="text-gray-400 text-base leading-relaxed mb-6">
              Ominvo monitors your Google Business Profile around the clock. The moment a review appears — 5-star praise or 1-star complaint — you get an email with the full text, the star rating, and a direct link to reply. No manual checking. No missed reviews. No surprises.
            </p>
            <div className="flex items-baseline gap-2">
              <span className="text-[#F5B84B] font-bold text-3xl font-serif">&lt; 60</span>
              <span className="text-gray-400 text-sm">seconds to detect a new review</span>
            </div>
          </div>
        </div>

        {/* ROW 2: Text LEFT, Visual RIGHT — DOM order [visual, text], reordered on desktop */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-12 items-center w-full">
          {/* Visual — DOM first, pushed to right on desktop */}
          <div className="md:order-2 w-full bg-[#111111] border border-white/10 rounded-2xl p-6 min-h-[180px] md:h-72">
            <p className="text-gray-500 text-xs uppercase tracking-wider mb-4">AI REPLY DRAFT</p>
            <div className="bg-white/5 rounded-lg p-3 mb-3">
              <p className="text-[#F5B84B] text-xs mb-1">★★★ — Mike K.</p>
              <p className="text-gray-400 text-xs italic">
                Waited 30 mins past my appointment. Won&apos;t be back.
              </p>
            </div>
            <div className="bg-[#F5B84B]/5 border border-[#F5B84B]/20 rounded-lg p-3 mb-4">
              <p className="text-[#F5B84B] text-xs font-semibold mb-2">AI Draft</p>
              <p className="text-gray-300 text-xs leading-relaxed">
                &ldquo;Hi Mike, we sincerely apologise for the wait — this is not the experience we want for you. We have reviewed our scheduling and are making changes. We would love another chance to show you what we are really like.&rdquo;
              </p>
            </div>
            <div className="flex gap-3">
              <button className="text-black bg-white text-xs px-4 py-2 rounded-full font-semibold cursor-default">
                Post reply
              </button>
              <button className="border border-white/20 text-white text-xs px-4 py-2 rounded-full cursor-default">
                Edit first
              </button>
            </div>
          </div>

          {/* Text — DOM second, pulled to left on desktop */}
          <div className="md:order-1 w-full">
            <Zap size={28} className="text-[#F5B84B] mb-4" />
            <p className="text-xs uppercase tracking-widest text-gray-500 mb-3">AI REPLIES</p>
            <h3 className="font-serif text-3xl text-white mb-4">
              Replies that sound like you. Ready in 10 seconds.
            </h3>
            <p className="text-gray-400 text-base leading-relaxed mb-6">
              Claude AI reads the review, understands the context — complaint, compliment, or question — and writes a reply in your tone. It references specific details from the review, not a generic template. Edit one word or post it straight. Either way, it takes under a minute.
            </p>
            <div className="flex items-baseline gap-2">
              <span className="text-[#F5B84B] font-bold text-3xl font-serif">8–12</span>
              <span className="text-gray-400 text-sm">seconds to generate a personalised reply</span>
            </div>
          </div>
        </div>

        {/* ROW 3: Visual LEFT, Text RIGHT */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-12 items-center w-full">
          {/* Visual */}
          <div className="bg-[#111111] border border-white/10 rounded-2xl p-6 min-h-[180px] md:h-72">
            <p className="text-gray-500 text-xs uppercase tracking-wider mb-4">30-DAY TREND</p>
            <svg width="100%" height="120" viewBox="0 0 300 140" preserveAspectRatio="none" style={{ display: 'block', maxWidth: '100%' }}>
              <line x1="0" y1="35" x2="300" y2="35" stroke="rgba(255,255,255,0.05)" strokeWidth="1"/>
              <line x1="0" y1="70" x2="300" y2="70" stroke="rgba(255,255,255,0.05)" strokeWidth="1"/>
              <line x1="0" y1="105" x2="300" y2="105" stroke="rgba(255,255,255,0.05)" strokeWidth="1"/>
              <path
                d="M0,112 C30,108 60,100 90,88 S150,70 180,58 S240,38 300,22 L300,140 L0,140 Z"
                fill="rgba(245,184,75,0.08)"
              />
              <path
                d="M0,112 C30,108 60,100 90,88 S150,70 180,58 S240,38 300,22"
                fill="none"
                stroke="#F5B84B"
                strokeWidth="2"
                strokeLinecap="round"
              />
              <circle cx="300" cy="22" r="4" fill="#F5B84B"/>
              <circle cx="0" cy="112" r="4" fill="rgba(245,184,75,0.4)"/>
            </svg>
            <div className="flex justify-between mt-2">
              <span className="text-gray-600 text-xs">Day 1</span>
              <span className="text-[#F5B84B] text-sm font-semibold">4.1★ → 4.3★</span>
              <span className="text-gray-600 text-xs">Day 30</span>
            </div>
          </div>

          {/* Text */}
          <div>
            <TrendingUp size={28} className="text-[#F5B84B] mb-4" />
            <p className="text-xs uppercase tracking-widest text-gray-500 mb-3">ANALYTICS</p>
            <h3 className="font-serif text-3xl text-white mb-4">
              Watch your rating climb in real time.
            </h3>
            <p className="text-gray-400 text-base leading-relaxed mb-6">
              Your dashboard tracks your reply rate, rating trend, and response time every day. Businesses that reply to over 95% of their reviews consistently rank higher in Google Maps search results. We show you exactly where you stand and what to do next.
            </p>
            <div className="flex items-baseline gap-2">
              <span className="text-[#F5B84B] font-bold text-3xl font-serif">0.2★</span>
              <span className="text-gray-400 text-sm">average rating improvement within 90 days of active reply management</span>
            </div>
          </div>
        </div>

      </div>
    </section>
  );
}
