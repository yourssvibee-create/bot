'use client'

import { useState, useEffect, useCallback } from 'react'
import type { ComponentType } from 'react'
import { Database, CreditCard, Mail, Zap, CheckCircle } from 'lucide-react'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'
import SunEffect from '@/components/home/SunEffect'

// ============================================================
// Types
// ============================================================

type ServiceStatus = 'ok' | 'degraded' | 'down'
type ServiceSummary = {
  service: string
  status: ServiceStatus
  response_time_ms: number | null
  checked_at: string | null
  uptime_24h: number
  uptime_90d: number
}
type StatusResponse = {
  overallStatus: ServiceStatus
  services: ServiceSummary[]
  fetched_at: string
}

// ============================================================
// Static maps
// ============================================================

const SERVICE_NAMES: Record<string, string> = {
  supabase: 'Database',
  stripe: 'Payments',
  resend: 'Email Delivery',
  anthropic: 'AI Engine',
}

const ICON_MAP: Record<string, ComponentType<{ size?: number; className?: string }>> = {
  supabase: Database,
  stripe: CreditCard,
  resend: Mail,
  anthropic: Zap,
}

// ============================================================
// Helpers
// ============================================================

function timeAgo(isoString: string): string {
  const diff = Date.now() - new Date(isoString).getTime()
  const seconds = Math.floor(diff / 1000)
  if (seconds < 10) return 'just now'
  if (seconds < 60) return `${seconds} seconds ago`
  const minutes = Math.floor(seconds / 60)
  if (minutes < 60) return `${minutes} minute${minutes === 1 ? '' : 's'} ago`
  const hours = Math.floor(minutes / 60)
  return `${hours} hour${hours === 1 ? '' : 's'} ago`
}

function statusDotClass(status: ServiceStatus): string {
  if (status === 'ok') return 'bg-[#F5B84B]'
  if (status === 'degraded') return 'bg-[#F59E0B]'
  return 'bg-[#EF4444]'
}

function statusTextClass(status: ServiceStatus): string {
  if (status === 'ok') return 'text-[#F5B84B]'
  if (status === 'degraded') return 'text-[#F59E0B]'
  return 'text-[#EF4444]'
}

function statusLabel(status: ServiceStatus): string {
  if (status === 'ok') return 'Operational'
  if (status === 'degraded') return 'Degraded'
  return 'Down'
}

function overallHeading(status: ServiceStatus): string {
  if (status === 'ok') return 'All Systems Operational'
  if (status === 'degraded') return 'Degraded Performance'
  return 'Service Disruption'
}

function uptimeBarClass(pct: number): string {
  if (pct >= 99.5) return 'bg-[#F5B84B]'
  if (pct >= 95) return 'bg-[#F59E0B]'
  return 'bg-[#EF4444]'
}

function pillClass(status: ServiceStatus): string {
  if (status === 'ok') return 'border-[#F5B84B]/30 text-[#F5B84B] bg-[#F5B84B]/10'
  if (status === 'degraded') return 'border-[#F59E0B]/30 text-[#F59E0B] bg-[#F59E0B]/10'
  return 'border-[#EF4444]/30 text-[#EF4444] bg-[#EF4444]/10'
}

// ============================================================
// Component
// ============================================================

export default function StatusClient({ initialData }: { initialData: StatusResponse | null }) {
  const [data, setData] = useState<StatusResponse | null>(initialData)
  const [loading, setLoading] = useState(false)
  const [lastFetched, setLastFetched] = useState<Date | null>(initialData ? new Date() : null)

  const fetchStatus = useCallback(async () => {
    setLoading(true)
    try {
      const res = await fetch('/api/status', { cache: 'no-store' })
      if (res.ok) {
        setData(await res.json())
        setLastFetched(new Date())
      }
    } catch {
      // Silent — keep stale data visible rather than blanking the page
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchStatus()
    const interval = setInterval(fetchStatus, 60_000)
    return () => clearInterval(interval)
  }, [fetchStatus])

  const overall = data?.overallStatus ?? 'ok'

  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white overflow-hidden">
      <SiteHeader />

      {/* HERO */}
      <section className="relative pt-16 pb-12 md:pt-24 md:pb-16">
        <SunEffect />
        <div className="relative z-10 max-w-3xl mx-auto px-6 text-center">
          <p className="text-xs font-medium tracking-widest uppercase text-[#F5B84B] mb-4">
            SYSTEM STATUS
          </p>
          <h1
            className="font-serif text-4xl md:text-5xl font-bold leading-tight mb-4"
            style={{
              background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)',
              WebkitBackgroundClip: 'text',
              backgroundClip: 'text',
              color: 'transparent',
            }}
          >
            {overallHeading(overall)}
          </h1>
          <p className="text-gray-400 text-base md:text-lg mb-6">
            Real-time status for all Ominvo services.{' '}
            {loading
              ? 'Refreshing...'
              : lastFetched
              ? `Last checked: ${timeAgo(lastFetched.toISOString())}`
              : 'Checking...'}
          </p>
          <div className={`inline-flex items-center gap-2 px-4 py-1.5 rounded-full border text-sm font-medium ${pillClass(overall)}`}>
            <span className={`w-2 h-2 rounded-full ${statusDotClass(overall)}`} />
            {statusLabel(overall)}
          </div>
        </div>
      </section>

      <div className="max-w-5xl mx-auto px-6 pb-24 space-y-16">

        {/* SERVICE CARDS */}
        <section>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {data ? (
              data.services.map(svc => {
                const Icon = ICON_MAP[svc.service] ?? Zap
                const name = SERVICE_NAMES[svc.service] ?? svc.service
                return (
                  <div
                    key={svc.service}
                    className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6"
                  >
                    <div className="flex items-start justify-between mb-4">
                      <div className="flex items-center gap-3">
                        <Icon size={20} className="text-gray-400" />
                        <span className="font-medium text-white">{name}</span>
                      </div>
                      <div className="flex items-center gap-2">
                        <span className={`w-2 h-2 rounded-full ${statusDotClass(svc.status)}`} />
                        <span className={`text-xs font-medium ${statusTextClass(svc.status)}`}>
                          {statusLabel(svc.status)}
                        </span>
                      </div>
                    </div>

                    <div className="flex items-center justify-between text-sm mb-3">
                      <span className="text-gray-500">Response time</span>
                      <span className="text-gray-300 font-mono text-xs">
                        {svc.response_time_ms != null ? `${svc.response_time_ms}ms` : '—'}
                      </span>
                    </div>

                    <div className="flex items-center gap-2 mb-3">
                      <span className="text-xs px-2 py-0.5 rounded-full bg-white/5 border border-white/10 text-gray-400">
                        24h: {svc.uptime_24h.toFixed(1)}%
                      </span>
                      <span className="text-xs px-2 py-0.5 rounded-full bg-white/5 border border-white/10 text-gray-400">
                        90d: {svc.uptime_90d.toFixed(1)}%
                      </span>
                    </div>

                    <p className="text-xs text-gray-600">
                      {svc.checked_at ? `Checked ${timeAgo(svc.checked_at)}` : 'Not yet checked'}
                    </p>
                  </div>
                )
              })
            ) : (
              Array.from({ length: 4 }).map((_, i) => (
                <div
                  key={i}
                  className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6 animate-pulse"
                >
                  <div className="h-5 bg-white/10 rounded w-1/3 mb-4" />
                  <div className="h-4 bg-white/5 rounded w-full mb-2" />
                  <div className="h-4 bg-white/5 rounded w-2/3" />
                </div>
              ))
            )}
          </div>
        </section>

        {/* UPTIME */}
        <section>
          <h2 className="font-serif text-2xl font-bold text-white mb-6">Uptime</h2>
          <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl divide-y divide-white/[0.06]">
            {data ? (
              data.services.map(svc => {
                const name = SERVICE_NAMES[svc.service] ?? svc.service
                const pct = svc.uptime_90d
                return (
                  <div key={svc.service} className="flex items-center gap-4 px-6 py-4">
                    <span className="text-sm text-gray-300 w-28 flex-shrink-0">{name}</span>
                    <div className="flex-1 h-1.5 bg-white/10 rounded-full overflow-hidden">
                      <div
                        className={`h-full rounded-full ${uptimeBarClass(pct)}`}
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                    <span className="text-xs text-gray-400 w-36 text-right flex-shrink-0">
                      {pct.toFixed(2)}% past 90 days
                    </span>
                  </div>
                )
              })
            ) : (
              <div className="px-6 py-8 text-center text-gray-500 text-sm">
                Loading uptime data...
              </div>
            )}
          </div>
        </section>

        {/* INCIDENTS */}
        <section>
          <h2 className="font-serif text-2xl font-bold text-white mb-6">Incident History</h2>
          <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-12 text-center">
            <CheckCircle size={32} className="text-[#F5B84B] mx-auto mb-4 opacity-60" />
            <p className="text-gray-500 text-sm">No incidents reported in the past 90 days.</p>
          </div>
        </section>

        {/* SUBSCRIBE */}
        <section>
          <h2 className="font-serif text-2xl font-bold text-white mb-2">
            Get notified of incidents
          </h2>
          <p className="text-gray-400 text-sm mb-6">
            Email notifications for incidents and maintenance windows. Coming soon.
          </p>
          <div className="flex flex-col sm:flex-row gap-3 max-w-md">
            <input
              type="email"
              placeholder="your@email.com"
              className="flex-1 px-4 py-2.5 bg-white/[0.04] border border-white/10 rounded-full text-sm text-white placeholder:text-gray-600 outline-none focus:border-[#F5B84B]/40 transition-colors"
            />
            <button
              // TODO: wire up incident subscription post-launch
              onClick={() => {}}
              className="px-6 py-2.5 border border-[#F5B84B]/60 rounded-full text-sm font-medium text-[#F5B84B] hover:bg-[#F5B84B] hover:text-black transition-all duration-300"
            >
              Notify me
            </button>
          </div>
        </section>

      </div>

      <SiteFooter />
    </div>
  )
}
