export default function DashboardLoading() {
  return (
    <div className="min-h-screen bg-ominvo-black flex flex-col">
      <header className="flex items-center justify-between px-6 py-5 md:px-12 border-b border-white/[0.08]">
        <div className="flex items-center gap-8">
          <div className="w-36 h-8 rounded-md bg-white/[0.06] animate-pulse" />
          <div className="w-64 h-5 rounded-md bg-white/[0.06] animate-pulse" />
        </div>
        <div className="w-20 h-8 rounded-lg bg-white/[0.06] animate-pulse" />
      </header>

      <main className="flex-1 px-6 py-10 md:px-12 pb-24 md:pb-10">
        <div className="max-w-4xl mx-auto">

          <div className="mb-10">
            <div className="w-32 h-8 rounded-md bg-white/[0.06] animate-pulse mb-2" />
            <div className="w-56 h-4 rounded-md bg-white/[0.06] animate-pulse" />
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
            <div className="h-20 rounded-2xl bg-white/[0.06] animate-pulse" />
            <div className="h-20 rounded-2xl bg-white/[0.06] animate-pulse" />
            <div className="h-20 rounded-2xl bg-white/[0.06] animate-pulse" />
            <div className="h-20 rounded-2xl bg-white/[0.06] animate-pulse" />
          </div>

          <div className="h-40 rounded-2xl w-full bg-white/[0.06] animate-pulse mb-8" />

          <div className="h-64 rounded-2xl w-full bg-white/[0.06] animate-pulse mb-8" />

        </div>
      </main>
    </div>
  )
}
