export default function SettingsLoading() {
  return (
    <div className="min-h-screen bg-ominvo-black flex flex-col">
      <header className="flex items-center justify-between px-6 py-5 md:px-12 border-b border-white/[0.08]">
        <div className="flex items-center gap-8">
          <div className="w-36 h-8 rounded-md bg-white/[0.06] animate-pulse" />
          <div className="w-64 h-5 rounded-md bg-white/[0.06] animate-pulse" />
        </div>
        <div className="flex items-center gap-4">
          <div className="w-40 h-4 rounded-md bg-white/[0.06] animate-pulse hidden md:block" />
          <div className="w-20 h-8 rounded-lg bg-white/[0.06] animate-pulse" />
        </div>
      </header>

      <main className="flex-1 px-6 py-10 md:px-12 pb-24 md:pb-10">
        <div className="max-w-2xl mx-auto">

          <div className="mb-10">
            <div className="w-28 h-8 rounded-md bg-white/[0.06] animate-pulse mb-2" />
            <div className="w-64 h-4 rounded-md bg-white/[0.06] animate-pulse" />
          </div>

          <div className="space-y-6">

            {/* Business Info card */}
            <div className="rounded-2xl bg-white/[0.02] border border-white/[0.08] p-6">
              <div className="w-32 h-4 rounded-md bg-white/[0.06] animate-pulse mb-4" />
              <div className="w-full h-12 rounded-lg bg-white/[0.06] animate-pulse mb-3" />
              <div className="w-full h-12 rounded-lg bg-white/[0.06] animate-pulse" />
            </div>

            {/* Password card */}
            <div className="rounded-2xl bg-white/[0.02] border border-white/[0.08] p-6">
              <div className="w-24 h-4 rounded-md bg-white/[0.06] animate-pulse mb-4" />
              <div className="w-full h-12 rounded-lg bg-white/[0.06] animate-pulse mb-3" />
              <div className="w-full h-12 rounded-lg bg-white/[0.06] animate-pulse" />
            </div>

            {/* Notifications card */}
            <div className="rounded-2xl bg-white/[0.02] border border-white/[0.08] p-6">
              <div className="w-32 h-4 rounded-md bg-white/[0.06] animate-pulse mb-4" />
              <div className="space-y-3">
                <div className="w-full h-10 rounded-lg bg-white/[0.06] animate-pulse" />
                <div className="w-full h-10 rounded-lg bg-white/[0.06] animate-pulse" />
                <div className="w-full h-10 rounded-lg bg-white/[0.06] animate-pulse" />
              </div>
            </div>

            {/* Billing card */}
            <div className="rounded-2xl bg-white/[0.02] border border-white/[0.08] p-6">
              <div className="w-32 h-4 rounded-md bg-white/[0.06] animate-pulse mb-4" />
              <div className="w-full h-20 rounded-lg bg-white/[0.06] animate-pulse mb-4" />
              <div className="w-32 h-10 rounded-lg bg-white/[0.06] animate-pulse" />
            </div>

          </div>

        </div>
      </main>
    </div>
  )
}
