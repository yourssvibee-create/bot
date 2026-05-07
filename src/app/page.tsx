import Link from "next/link";

export default function Home() {
  return (
    <div className="min-h-screen bg-ominvo-black flex flex-col">
      {/* Nav */}
      <header className="flex items-center justify-between px-6 py-5 md:px-12 border-b border-white/[0.08]">
        <span className="text-white font-medium tracking-wider text-sm uppercase">
          OMINVO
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
      <main className="flex flex-1 flex-col items-center justify-center text-center px-6 py-24">
        <p className="text-ominvo-success text-sm font-medium tracking-widest uppercase mb-6">
          AI Review Management
        </p>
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
          Free forever on Noob tier · Chad $30/mo · GigaChad $99/mo
        </p>
      </main>
    </div>
  );
}
