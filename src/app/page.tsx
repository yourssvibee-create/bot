import Link from "next/link";
import Image from "next/image";

export default function Home() {
  return (
    <div className="min-h-screen bg-ominvo-black flex flex-col">
      {/* Nav */}
      <header className="flex items-center justify-between px-6 py-5 md:px-12 border-b border-white/[0.08]">
        <span>
          <Image
            src="/brand/ominvo-logo-horizontal.svg"
            alt="Ominvo"
            width={140}
            height={36}
            priority
          />
        </span>
        <nav className="flex items-center gap-6 text-sm">
          <Link href="#features" className="text-gray-400 hover:text-white transition-colors">
            Features
          </Link>
          <Link href="#pricing" className="text-gray-400 hover:text-white transition-colors">
            Pricing
          </Link>
          <Link href="/login" className="text-gray-400 hover:text-white transition-colors">
            Login
          </Link>
        </nav>
      </header>

      {/* Hero */}
      <main className="flex flex-1 flex-col relative text-center">
        {/* Sunray SVG — behind all content */}
        <svg
          className="absolute inset-0 w-full h-full z-0"
          viewBox="0 0 1440 900"
          preserveAspectRatio="none"
          aria-hidden="true"
          style={{ pointerEvents: "none" }}
        >
          <defs>
            <radialGradient id="apex-glow" cx="50%" cy="0%" r="40%" fx="50%" fy="0%">
              <stop offset="0%" stopColor="white" stopOpacity="0.12" />
              <stop offset="100%" stopColor="white" stopOpacity="0" />
            </radialGradient>
          </defs>
          {/* Radial glow at apex */}
          <rect width="1440" height="900" fill="url(#apex-glow)" />
          {/* Sunray lines */}
          <g opacity="0.1" stroke="white" strokeWidth="1">
            <line x1="720" y1="0" x2="0" y2="300" />
            <line x1="720" y1="0" x2="0" y2="500" />
            <line x1="720" y1="0" x2="0" y2="700" />
            <line x1="720" y1="0" x2="0" y2="900" />
            <line x1="720" y1="0" x2="160" y2="900" />
            <line x1="720" y1="0" x2="320" y2="900" />
            <line x1="720" y1="0" x2="480" y2="900" />
            <line x1="720" y1="0" x2="640" y2="900" />
            <line x1="720" y1="0" x2="720" y2="900" />
            <line x1="720" y1="0" x2="800" y2="900" />
            <line x1="720" y1="0" x2="960" y2="900" />
            <line x1="720" y1="0" x2="1120" y2="900" />
            <line x1="720" y1="0" x2="1280" y2="900" />
            <line x1="720" y1="0" x2="1440" y2="900" />
            <line x1="720" y1="0" x2="1440" y2="700" />
            <line x1="720" y1="0" x2="1440" y2="500" />
            <line x1="720" y1="0" x2="1440" y2="300" />
          </g>
          {/* Apex anchor dot */}
          <circle cx="720" cy="0" r="4" fill="white" opacity="0.4" />
        </svg>

        {/* Hero content */}
        <div className="flex flex-1 flex-col items-center justify-center px-6 py-24 relative z-10">
          <h1 className="font-serif text-5xl md:text-7xl font-semibold text-white leading-tight max-w-3xl mb-6">
            Turn customer voices into growth.
          </h1>
          <p className="text-gray-400 text-lg md:text-xl max-w-xl leading-relaxed mb-10">
            Ominvo listens to every review, drafts the perfect reply, and surfaces insights that help your business improve — automatically.
          </p>
          <div className="flex flex-col sm:flex-row items-center gap-4">
            <Link
              href="/signup"
              className="inline-flex items-center justify-center rounded-full bg-white text-black font-medium text-sm px-8 py-3 hover:bg-gray-100 transition-colors"
            >
              Start free — no card needed
            </Link>
            <Link
              href="#features"
              className="inline-flex items-center justify-center rounded-full border border-white/[0.12] text-white font-medium text-sm px-8 py-3 hover:border-white/30 transition-colors"
            >
              See how it works
            </Link>
          </div>
          <p className="mt-6 text-gray-600 text-xs">
            ★★★★★&nbsp;&nbsp;Trusted by 500+ businesses · No credit card required
          </p>
        </div>

        {/* Stat bar */}
        <div className="relative z-10 border-t border-white/[0.08] px-6 py-5">
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-y-5 max-w-3xl mx-auto">
            <div className="flex flex-col items-center gap-1">
              <span className="text-2xl font-semibold text-white">12,400+</span>
              <span className="text-[10px] uppercase tracking-wider text-gray-500">Reviews Managed</span>
            </div>
            <div className="flex flex-col items-center gap-1">
              <span className="text-2xl font-semibold text-white">3.2 min</span>
              <span className="text-[10px] uppercase tracking-wider text-gray-500">Avg Response Time</span>
            </div>
            <div className="flex flex-col items-center gap-1">
              <span className="text-2xl font-semibold text-white">94%</span>
              <span className="text-[10px] uppercase tracking-wider text-gray-500">Response Rate</span>
            </div>
            <div className="flex flex-col items-center gap-1">
              <span className="text-2xl font-semibold text-white">4.7★</span>
              <span className="text-[10px] uppercase tracking-wider text-gray-500">User Rating</span>
            </div>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="py-8 text-center text-sm text-gray-500 font-sans">
        © 2025 Ominvo Inc. ·{" "}
        <Link href="/privacy" className="text-gray-400 hover:text-white transition-colors">
          Privacy Policy
        </Link>
        {" · "}
        <Link href="/terms" className="text-gray-400 hover:text-white transition-colors">
          Terms of Service
        </Link>
      </footer>
    </div>
  );
}
