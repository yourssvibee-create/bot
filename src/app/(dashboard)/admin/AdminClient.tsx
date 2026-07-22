'use client'

import { useState, useEffect, type ReactElement } from 'react'
import { Loader2, Check, XCircle, Database, CreditCard, Mail, Zap, RefreshCw, Activity } from 'lucide-react'
import { BLOCK_REASON_TEMPLATES } from '@/lib/block-reasons'
import OutreachTab from './OutreachTab'

type User = {
  id: string
  email: string
  business_id: string | null
  business_name: string | null
  business_type: string | null
  subscription_tier: string
  subscription_status: string
  risk_level: 'green' | 'yellow' | 'red'
  created_at: string
  stripe_customer_id: string | null
  last_active_date?: string | null
  is_blocked: boolean
}

type TierEvent = {
  id: string
  user_id: string
  from_tier: string | null
  to_tier: string
  changed_by: string
  created_at: string
}

type RevenueData = {
  mrr: number
  arpu: number
  totalPaying: number
  breakdown: { chad: number; gigachad: number; chadMrr: number; gigachadMrr: number; unknown: number }
  fetchedAt: string
}

type HealthStatus = 'ok' | 'degraded' | 'down'
type HealthEntry = {
  id: string
  service: string
  status: HealthStatus
  response_time_ms: number | null
  checked_at: string
}
type HealthData = {
  services: {
    service: string
    status: HealthStatus
    response_time_ms: number | null
    checked_at: string | null
    uptime_24h: number
    uptime_90d: number
  }[]
  overallStatus: HealthStatus
  recentLogs: HealthEntry[]
  fetchedAt: string
}

interface HealthLogRow {
  id: string
  service: 'supabase' | 'stripe' | 'resend' | 'anthropic'
  status: 'ok' | 'degraded' | 'down'
  response_time_ms: number | null
  error_message: string | null
  checked_at: string
}
interface HealthLogsResponse {
  logs: HealthLogRow[]
  count: number
  filters: { limit: number; service: string | null; status: string | null; since: string | null }
  fetchedAt: string
}

type RowState = 'idle' | 'saving' | 'saved' | 'error'
type Tab = 'overview' | 'customers' | 'tier_movements' | 'at_risk' | 'revenue' | 'health' | 'testimonials' | 'blocked' | 'appeals' | 'suspicious_signups' | 'ip_abuse' | 'errors' | 'outreach'

type Testimonial = {
  id: string
  business_id: string
  submitted_by_user_id: string
  full_name: string
  review_text: string
  business_type: string
  other_business_type: string | null
  status: 'approved' | 'flagged' | 'rejected'
  created_at: string
}

type BlockedBusiness = {
  id: string
  business_id: string
  business_name: string
  subscription_tier_at_block: string
  reason: string
  blocked_at: string
  blocked_by_email: string
}

type IpAbuseBusiness = {
  id: string
  name: string
  tier: string
  account_age_days: number
  signed_up_from_this_ip: boolean
  ai_replies_30d: number
  hits: number
  risk: 'red' | 'yellow' | 'green'
}
type IpAbuseGroup = {
  ip_address: string
  total_hits: number
  hourly_hits: number
  daily_hits: number
  first_seen: string
  last_seen: string
  signups_from_ip_24h: number
  businesses: IpAbuseBusiness[]
  reviewed: boolean
}

type SuspiciousGroup = {
  ip_address: string
  emails: string[]
  count: number
  first_seen: string
  last_seen: string
  outcomes: string[]
  reviewed: boolean
}

type ErrorIssue = {
  id: string
  shortId: string
  title: string
  culprit: string | null
  level: string
  status: string
  count: string
  userCount: number
  firstSeen: string
  lastSeen: string
  permalink: string
  metadataValue: string | null
  metadataType: string | null
}
type ErrorsData = {
  issues: ErrorIssue[]
  count: number
  filters: { statsPeriod: string; level: string; environment: string; limit: number }
  fetchedAt: string
}

const TABS: { id: Tab; label: string }[] = [
  { id: 'overview', label: 'Overview' },
  { id: 'customers', label: 'Customers' },
  { id: 'tier_movements', label: 'Tier Movements' },
  { id: 'at_risk', label: 'At-Risk' },
  { id: 'revenue', label: 'Revenue' },
  { id: 'health', label: 'Health' },
  { id: 'testimonials', label: 'Testimonials' },
  { id: 'blocked', label: 'Blocked' },
  { id: 'appeals', label: 'Appeals' },
  { id: 'suspicious_signups', label: 'Suspicious Signups' },
  { id: 'ip_abuse', label: 'IP Abuse' },
  { id: 'errors', label: 'Errors' },
  { id: 'outreach', label: 'Outreach' },
]

function timeAgo(iso: string): string {
  const diff = Date.now() - new Date(iso).getTime()
  const s = Math.floor(diff / 1000)
  if (s < 10) return 'Just now'
  if (s < 60) return `${s}s ago`
  const m = Math.floor(s / 60)
  if (m < 60) return `${m} min ago`
  const h = Math.floor(m / 60)
  if (h < 24) return `${h}h ago`
  const d = Math.floor(h / 24)
  return `${d}d ago`
}

type PendingAppeal = {
  id: string
  blocked_business_id: string
  business_id: string
  business_name: string
  submitter_email: string
  message: string
  submitted_at: string
}

interface AdminClientProps {
  initialUsers: User[]
  tierHistory: TierEvent[]
  initialFlagged: Testimonial[]
  initialBlockedList: BlockedBusiness[]
  initialAppeals: PendingAppeal[]
}

export default function AdminClient({
  initialUsers,
  tierHistory,
  initialFlagged,
  initialBlockedList,
  initialAppeals,
}: AdminClientProps) {
  const [users, setUsers] = useState<User[]>(initialUsers)
  const [rowState, setRowState] = useState<Map<string, RowState>>(new Map())
  const [activeTab, setActiveTab] = useState<Tab>('customers')
  const [revenueData, setRevenueData] = useState<RevenueData | null>(null)
  const [revenueLoading, setRevenueLoading] = useState(false)
  const [revenueError, setRevenueError] = useState<string | null>(null)
  const [healthData, setHealthData] = useState<HealthData | null>(null)
  const [healthLoading, setHealthLoading] = useState(false)
  const [healthError, setHealthError] = useState<string | null>(null)
  const [logsData, setLogsData] = useState<HealthLogsResponse | null>(null)
  const [logsLoading, setLogsLoading] = useState(false)
  const [logsError, setLogsError] = useState<string | null>(null)
  const [logsServiceFilter, setLogsServiceFilter] = useState<string>('all')
  const [logsStatusFilter, setLogsStatusFilter] = useState<string>('all')
  const [logsLimit, setLogsLimit] = useState<number>(100)
  const [logsRange, setLogsRange] = useState<'1h' | '6h' | '24h' | 'all'>('6h')
  const [testimonialsData, setTestimonialsData] = useState<Testimonial[] | null>(initialFlagged)
  const [testimonialsLoading, setTestimonialsLoading] = useState(false)
  const [testimonialsError, setTestimonialsError] = useState<string | null>(null)
  const [testimonialRowState, setTestimonialRowState] = useState<Map<string, RowState>>(new Map())
  const [riskRowState, setRiskRowState] = useState<Map<string, RowState>>(new Map())
  const [blockedList, setBlockedList] = useState<BlockedBusiness[]>(initialBlockedList)
  const [blockPickerBusinessId, setBlockPickerBusinessId] = useState<string>('')
  const [blockPickerReason, setBlockPickerReason] = useState('')
  const [blockPickerSubmitting, setBlockPickerSubmitting] = useState(false)
  const [blockPickerError, setBlockPickerError] = useState<string | null>(null)
  const [appeals, setAppeals] = useState<PendingAppeal[]>(initialAppeals)
  const [appealModal, setAppealModal] = useState<PendingAppeal | null>(null)
  const [decisionNote, setDecisionNote] = useState('')
  const [decidingAppeal, setDecidingAppeal] = useState(false)
  const [decisionError, setDecisionError] = useState<string | null>(null)

  // Suspicious signups tab
  const [suspiciousData, setSuspiciousData] = useState<{ groups: SuspiciousGroup[]; fetchedAt: string } | null>(null)
  const [suspiciousLoading, setSuspiciousLoading] = useState(false)
  const [suspiciousError, setSuspiciousError] = useState<string | null>(null)
  const [suspiciousReviewState, setSuspiciousReviewState] = useState<Map<string, RowState>>(new Map())
  const [ipAbuseData, setIpAbuseData] = useState<{ groups: IpAbuseGroup[]; fetchedAt: string } | null>(null)
  const [ipAbuseLoading, setIpAbuseLoading] = useState(false)
  const [ipAbuseError, setIpAbuseError] = useState<string | null>(null)
  const [ipAbuseReviewState, setIpAbuseReviewState] = useState<Map<string, 'loading' | 'success' | 'error'>>(new Map())
  const [ipAbuseBlockState, setIpAbuseBlockState] = useState<Map<string, 'loading' | 'success' | 'error'>>(new Map())
  const [errorsData, setErrorsData] = useState<ErrorsData | null>(null)
  const [errorsLoading, setErrorsLoading] = useState(false)
  const [errorsError, setErrorsError] = useState<string | null>(null)
  const [errorsStatsPeriod, setErrorsStatsPeriod] = useState<'1h' | '24h' | '7d' | '14d' | '30d'>('24h')
  const [errorsLevel, setErrorsLevel] = useState<'all' | 'error' | 'warning' | 'info' | 'fatal'>('all')

  const userMap = new Map(users.map(u => [u.id, u]))

  async function loadErrors() {
    setErrorsLoading(true)
    setErrorsError(null)
    try {
      const params = new URLSearchParams({
        statsPeriod: errorsStatsPeriod,
        level: errorsLevel,
      })
      const res = await fetch(`/api/admin/sentry-issues?${params.toString()}`)
      if (!res.ok) {
        const json = await res.json().catch(() => ({}))
        throw new Error((json as { error?: string }).error ?? `Failed: ${res.status}`)
      }
      const json = await res.json()
      setErrorsData(json)
    } catch (e) {
      setErrorsError(e instanceof Error ? e.message : 'Failed to load Sentry issues')
    } finally {
      setErrorsLoading(false)
    }
  }

  // Load errors when Errors tab first opened (one-time auto-load)
  useEffect(() => {
    if (activeTab !== 'errors' || errorsData !== null || errorsLoading) return
    loadErrors()
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeTab, errorsData, errorsLoading])

  // Fetch revenue data once when the tab is first opened
  useEffect(() => {
    if (activeTab !== 'revenue' || revenueData !== null || revenueLoading) return
    setRevenueLoading(true)
    setRevenueError(null)
    fetch('/api/admin/revenue')
      .then(res => res.ok ? res.json() : res.json().then(d => Promise.reject(d.error ?? 'Error')))
      .then((data: RevenueData) => setRevenueData(data))
      .catch(err => setRevenueError(typeof err === 'string' ? err : 'Failed to load revenue data'))
      .finally(() => setRevenueLoading(false))
  }, [activeTab, revenueData, revenueLoading])

  // Fetch health data once when the tab is first opened (uses public /api/status — no admin auth needed)
  useEffect(() => {
    if (activeTab !== 'health' || healthData !== null || healthLoading) return
    setHealthLoading(true)
    setHealthError(null)
    fetch('/api/status')
      .then(res => res.ok ? res.json() : res.json().then(d => Promise.reject(d.error ?? 'Error')))
      .then((data: { overallStatus: HealthStatus; services: HealthData['services']; fetched_at: string }) =>
        setHealthData({
          services: data.services,
          overallStatus: data.overallStatus,
          recentLogs: [],
          // Note: raw logs require /api/admin/health-logs — Day 33
          fetchedAt: data.fetched_at,
        })
      )
      .catch(err => setHealthError(typeof err === 'string' ? err : 'Failed to load health data'))
      .finally(() => setHealthLoading(false))
  }, [activeTab, healthData, healthLoading])

  async function loadHealthLogs() {
    setLogsLoading(true)
    setLogsError(null)
    try {
      const params = new URLSearchParams()
      params.set('limit', String(logsLimit))
      if (logsServiceFilter !== 'all') params.set('service', logsServiceFilter)
      if (logsStatusFilter !== 'all') params.set('status', logsStatusFilter)
      if (logsRange !== 'all') {
        const rangeMs: Record<string, number> = { '1h': 3.6e6, '6h': 2.16e7, '24h': 8.64e7 }
        const ms = rangeMs[logsRange]
        if (ms) params.set('since', new Date(Date.now() - ms).toISOString())
      }
      const res = await fetch(`/api/admin/health-logs?${params.toString()}`)
      if (!res.ok) throw new Error(`Failed: ${res.status}`)
      const json = await res.json()
      setLogsData(json)
    } catch (e) {
      setLogsError(e instanceof Error ? e.message : 'Failed to load logs')
    } finally {
      setLogsLoading(false)
    }
  }

  // Load logs when Health tab first opened
  useEffect(() => {
    if (activeTab !== 'health' || logsData !== null || logsLoading) return
    loadHealthLogs()
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeTab, logsData, logsLoading])

  // Reload when filters change (only after initial load)
  useEffect(() => {
    if (activeTab !== 'health' || logsData === null) return
    loadHealthLogs()
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [logsServiceFilter, logsStatusFilter, logsLimit, logsRange])

  // Fetch suspicious signups once when the tab is first opened
  useEffect(() => {
    if (activeTab !== 'suspicious_signups' || suspiciousData !== null || suspiciousLoading) return
    setSuspiciousLoading(true)
    setSuspiciousError(null)
    fetch('/api/admin/suspicious-signups')
      .then(res => res.ok ? res.json() : res.json().then(d => Promise.reject(d.error ?? 'Error')))
      .then((data: { groups: SuspiciousGroup[]; fetchedAt: string }) => setSuspiciousData(data))
      .catch(err => setSuspiciousError(typeof err === 'string' ? err : 'Failed to load suspicious signups'))
      .finally(() => setSuspiciousLoading(false))
  }, [activeTab, suspiciousData, suspiciousLoading])

  useEffect(() => {
    if (activeTab !== 'ip_abuse' || ipAbuseData !== null || ipAbuseLoading) return
    setIpAbuseLoading(true)
    setIpAbuseError(null)
    fetch('/api/admin/ip-abuse')
      .then(res => res.ok ? res.json() : res.json().then(d => Promise.reject(d.error ?? 'Error')))
      .then((data: { groups: IpAbuseGroup[]; fetchedAt: string }) => setIpAbuseData(data))
      .catch(err => setIpAbuseError(typeof err === 'string' ? err : 'Failed to load IP abuse data'))
      .finally(() => setIpAbuseLoading(false))
  }, [activeTab, ipAbuseData, ipAbuseLoading])

  // Fetch flagged testimonials once when the tab is first opened (skips if SSR data already loaded)
  useEffect(() => {
    if (activeTab !== 'testimonials' || testimonialsData !== null || testimonialsLoading) return
    setTestimonialsLoading(true)
    setTestimonialsError(null)
    fetch('/api/admin/testimonials')
      .then(res => res.ok ? res.json() : res.json().then(d => Promise.reject(d.error ?? 'Error')))
      .then((data: Testimonial[]) => setTestimonialsData(data))
      .catch(err => setTestimonialsError(typeof err === 'string' ? err : 'Failed to load testimonials'))
      .finally(() => setTestimonialsLoading(false))
  }, [activeTab, testimonialsData, testimonialsLoading])

  async function handleTierChange(userId: string, newTier: string, prevTier: string) {
    setUsers(prev => prev.map(u => u.id === userId ? { ...u, subscription_tier: newTier } : u))
    setRowState(prev => new Map(prev).set(userId, 'saving'))

    try {
      const res = await fetch('/api/admin/update-tier', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ userId, tier: newTier }),
      })

      if (!res.ok) {
        throw new Error(await res.text())
      }

      setRowState(prev => new Map(prev).set(userId, 'saved'))
      setTimeout(() => {
        setRowState(prev => new Map(prev).set(userId, 'idle'))
      }, 1500)
    } catch (err) {
      console.error('Failed to update tier:', err)
      setUsers(prev => prev.map(u => u.id === userId ? { ...u, subscription_tier: prevTier } : u))
      setRowState(prev => new Map(prev).set(userId, 'error'))
      setTimeout(() => {
        setRowState(prev => new Map(prev).set(userId, 'idle'))
      }, 2500)
    }
  }

  function renderOverview() {
    const now = new Date()
    const sevenDaysAgo = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000)
    const thisWeek = users.filter(u => new Date(u.created_at) >= sevenDaysAgo).length
    const paying = users.filter(u => u.subscription_tier !== 'noob').length
    const noobCount = users.filter(u => u.subscription_tier === 'noob').length
    const chadCount = users.filter(u => u.subscription_tier === 'chad').length
    const gigachadCount = users.filter(u => u.subscription_tier === 'gigachad').length

    const recentActivity = tierHistory.slice(0, 10)

    return (
      <div>
        <div className="grid grid-cols-3 gap-3 mb-6">
          {[
            { label: 'Total Users', value: users.length, gold: false },
            { label: 'Paying Users', value: paying, gold: false },
            { label: 'Noob Users', value: noobCount, gold: false },
            { label: 'Chad Users', value: chadCount, gold: true },
            { label: 'GigaChad Users', value: gigachadCount, gold: true },
            { label: "This Week's Signups", value: thisWeek, gold: false },
          ].map(({ label, value, gold }) => (
            <div key={label} className="bg-white/5 border border-white/10 rounded-2xl p-4">
              <p className="text-xs text-gray-500 uppercase tracking-wide mb-1">{label}</p>
              <p className={`text-2xl font-semibold ${gold ? 'text-[#F5B84B]' : 'text-white'}`}>{value}</p>
            </div>
          ))}
        </div>

        <div className="bg-white/5 border border-white/10 rounded-2xl overflow-hidden">
          <div className="px-4 py-3 bg-white/[0.07]">
            <p className="text-xs text-gray-400 uppercase tracking-wide">Recent Activity</p>
          </div>
          {recentActivity.length === 0 ? (
            <p className="text-center text-gray-500 py-8">No tier changes yet.</p>
          ) : (
            recentActivity.map((event, i) => {
              const u = userMap.get(event.user_id)
              const isLast = i === recentActivity.length - 1
              return (
                <div
                  key={event.id}
                  className={`flex justify-between items-center px-4 py-2 text-sm ${isLast ? '' : 'border-b border-white/5'}`}
                >
                  <span className="font-mono text-gray-300 truncate max-w-[200px]">{u?.email ?? event.user_id}</span>
                  <span className="text-gray-300 mx-4">{event.from_tier ?? '—'} → {event.to_tier}</span>
                  <span className={`text-xs px-2 py-0.5 rounded-full ${event.changed_by === 'admin_override' ? 'bg-[#F5B84B]/20 text-[#F5B84B]' : 'bg-white/10 text-gray-400'}`}>
                    {event.changed_by === 'admin_override' ? 'Admin' : 'Stripe'}
                  </span>
                  <span className="text-xs text-gray-500 ml-4">{new Date(event.created_at).toISOString().slice(0, 10)}</span>
                </div>
              )
            })
          )}
        </div>
      </div>
    )
  }

  function renderCustomers() {
    const total = users.length
    const noobCount = users.filter(u => u.subscription_tier === 'noob').length
    const chadCount = users.filter(u => u.subscription_tier === 'chad').length
    const gigachadCount = users.filter(u => u.subscription_tier === 'gigachad').length

    return (
      <div>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-6">
          {[
            { label: 'Total Users', value: total, gold: false },
            { label: 'Noob', value: noobCount, gold: false },
            { label: 'Chad', value: chadCount, gold: true },
            { label: 'GigaChad', value: gigachadCount, gold: true },
          ].map(({ label, value, gold }) => (
            <div key={label} className="bg-white/5 border border-white/10 rounded-2xl p-4">
              <p className="text-xs text-gray-500 uppercase tracking-wide mb-1">{label}</p>
              <p className={`text-2xl font-semibold ${gold ? 'text-[#F5B84B]' : 'text-white'}`}>{value}</p>
            </div>
          ))}
        </div>

        {users.length === 0 ? (
          <p className="text-center text-gray-500 py-16">No users yet.</p>
        ) : (
          <div className="bg-white/5 border border-white/10 rounded-2xl overflow-x-auto">
            <table className="w-full min-w-[900px]">
              <thead>
                <tr className="bg-white/[0.07]">
                  <th className="text-left text-xs text-gray-400 uppercase tracking-wide px-4 py-3">Email</th>
                  <th className="text-left text-xs text-gray-400 uppercase tracking-wide px-4 py-3">Business</th>
                  <th className="text-left text-xs text-gray-400 uppercase tracking-wide px-4 py-3">Type</th>
                  <th className="text-left text-xs text-gray-400 uppercase tracking-wide px-4 py-3">Tier</th>
                  <th className="text-left text-xs text-gray-400 uppercase tracking-wide px-4 py-3">Status</th>
                  <th className="text-left text-xs text-gray-400 uppercase tracking-wide px-4 py-3">Signed Up</th>
                  <th className="text-left text-xs text-gray-400 uppercase tracking-wide px-4 py-3">Risk</th>
                </tr>
              </thead>
              <tbody>
                {users.map((user, i) => {
                  const state = rowState.get(user.id) ?? 'idle'
                  const isLast = i === users.length - 1
                  return (
                    <tr
                      key={user.id}
                      className={`hover:bg-white/[0.03] transition-colors ${isLast ? '' : 'border-b border-white/5'}`}
                    >
                      <td className="px-4 py-3">
                        <span className="font-mono text-sm truncate block max-w-[240px]">{user.email}</span>
                      </td>
                      <td className="px-4 py-3 text-sm text-gray-200">{user.business_name ?? '—'}</td>
                      <td className="px-4 py-3 text-xs text-gray-400 uppercase">{user.business_type ?? '—'}</td>
                      <td className="px-4 py-3">
                        <div className="flex items-center gap-2">
                          <select
                            value={user.subscription_tier}
                            disabled={state === 'saving'}
                            onChange={e => handleTierChange(user.id, e.target.value, user.subscription_tier)}
                            className="bg-[#161616] border border-white/15 rounded-lg px-3 py-1.5 text-sm text-white focus:border-[#F5B84B]/60 focus:outline-none transition-colors disabled:opacity-50"
                          >
                            <option value="noob">noob</option>
                            <option value="chad">chad</option>
                            <option value="gigachad">gigachad</option>
                          </select>
                          {state === 'saving' && <Loader2 size={14} className="text-gray-400 animate-spin" />}
                          {state === 'saved' && <Check size={14} className="text-green-400" />}
                          {state === 'error' && <XCircle size={14} className="text-red-400" />}
                        </div>
                      </td>
                      <td className="px-4 py-3 text-sm text-gray-400">{user.subscription_status}</td>
                      <td className="px-4 py-3 text-xs text-gray-500">
                        {new Date(user.created_at).toISOString().slice(0, 10)}
                      </td>
                      <td className="px-4 py-3">
                        {user.business_id ? (
                          <div className="flex items-center gap-2">
                            <select
                              value={user.risk_level ?? 'green'}
                              disabled={riskRowState.get(user.id) === 'saving'}
                              onChange={async (e) => {
                                const newLevel = e.target.value as 'green' | 'yellow' | 'red'
                                setRiskRowState((m) => new Map(m).set(user.id, 'saving'))
                                const res = await fetch('/api/admin/risk-level', {
                                  method: 'POST',
                                  headers: { 'Content-Type': 'application/json' },
                                  body: JSON.stringify({ business_id: user.business_id, risk_level: newLevel }),
                                })
                                if (res.ok) {
                                  setUsers((arr) => arr.map((u) => u.id === user.id ? { ...u, risk_level: newLevel } : u))
                                  setRiskRowState((m) => new Map(m).set(user.id, 'saved'))
                                  setTimeout(() => setRiskRowState((m) => { const n = new Map(m); n.delete(user.id); return n }), 1500)
                                } else {
                                  setRiskRowState((m) => new Map(m).set(user.id, 'error'))
                                }
                              }}
                              className="bg-[#161616] border border-white/15 rounded-lg px-2 py-1 text-xs text-white focus:border-[#F5B84B]/60 focus:outline-none transition-colors disabled:opacity-50"
                            >
                              <option value="green">🟢 Green</option>
                              <option value="yellow">🟡 Yellow</option>
                              <option value="red">🔴 Red</option>
                            </select>
                            {riskRowState.get(user.id) === 'saving' && <Loader2 size={12} className="text-gray-400 animate-spin" />}
                            {riskRowState.get(user.id) === 'saved' && <Check size={12} className="text-green-400" />}
                            {riskRowState.get(user.id) === 'error' && <XCircle size={12} className="text-red-400" />}
                          </div>
                        ) : (
                          <span className="text-gray-600 text-xs">—</span>
                        )}
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    )
  }

  function renderTierMovements() {
    const upgrades = tierHistory.filter(e => e.to_tier === 'chad' || e.to_tier === 'gigachad')
    const downgrades = tierHistory.filter(e => e.to_tier === 'noob')

    return (
      <div>
        <p className="text-xs uppercase tracking-wide text-gray-500 mb-3">Upgrades</p>
        {upgrades.length === 0 ? (
          <p className="text-gray-500 text-sm">No upgrades yet.</p>
        ) : (
          <div className="bg-white/5 border border-white/10 rounded-2xl overflow-hidden">
            {upgrades.map((event, i) => {
              const u = userMap.get(event.user_id)
              const isLast = i === upgrades.length - 1
              return (
                <div
                  key={event.id}
                  className={`flex justify-between items-center px-4 py-3 text-sm hover:bg-white/[0.03] transition-colors ${isLast ? '' : 'border-b border-white/5'}`}
                >
                  <span className="font-mono text-gray-300 truncate max-w-[200px]">{u?.email ?? event.user_id}</span>
                  <span className="text-gray-300 mx-4">{event.from_tier ?? '—'} → {event.to_tier}</span>
                  <span className={`text-xs px-2 py-0.5 rounded-full ${event.changed_by === 'admin_override' ? 'bg-[#F5B84B]/20 text-[#F5B84B]' : 'bg-white/10 text-gray-400'}`}>
                    {event.changed_by === 'admin_override' ? 'Admin' : 'Stripe'}
                  </span>
                  <span className="text-xs text-gray-500 ml-4">{new Date(event.created_at).toISOString().slice(0, 10)}</span>
                </div>
              )
            })}
          </div>
        )}

        <p className="text-xs uppercase tracking-wide text-gray-500 mb-3 mt-6">Downgrades / Cancellations</p>
        {downgrades.length === 0 ? (
          <p className="text-gray-500 text-sm">No downgrades yet.</p>
        ) : (
          <div className="bg-white/5 border border-white/10 rounded-2xl overflow-hidden">
            {downgrades.map((event, i) => {
              const u = userMap.get(event.user_id)
              const isLast = i === downgrades.length - 1
              return (
                <div
                  key={event.id}
                  className={`flex justify-between items-center px-4 py-3 text-sm hover:bg-white/[0.03] transition-colors ${isLast ? '' : 'border-b border-white/5'}`}
                >
                  <span className="font-mono text-gray-300 truncate max-w-[200px]">{u?.email ?? event.user_id}</span>
                  <span className="text-gray-300 mx-4">{event.from_tier ?? '—'} → {event.to_tier}</span>
                  <span className={`text-xs px-2 py-0.5 rounded-full ${event.changed_by === 'admin_override' ? 'bg-[#F5B84B]/20 text-[#F5B84B]' : 'bg-white/10 text-gray-400'}`}>
                    {event.changed_by === 'admin_override' ? 'Admin' : 'Stripe'}
                  </span>
                  <span className="text-xs text-gray-500 ml-4">{new Date(event.created_at).toISOString().slice(0, 10)}</span>
                </div>
              )
            })}
          </div>
        )}
      </div>
    )
  }

  function renderAtRisk() {
    const now = new Date()
    const sevenDaysAgo = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000)

    const inactive = users
      .filter(u => !u.last_active_date || new Date(u.last_active_date) < sevenDaysAgo)
      .sort((a, b) => {
        if (!a.last_active_date) return -1
        if (!b.last_active_date) return 1
        return new Date(a.last_active_date).getTime() - new Date(b.last_active_date).getTime()
      })

    return (
      <div>
        <p className="text-xs uppercase tracking-wide text-gray-500 mb-3">Inactive 7+ Days</p>
        {inactive.length === 0 ? (
          <p className="text-green-400 text-sm">All users active in the last 7 days.</p>
        ) : (
          <div className="bg-white/5 border border-white/10 rounded-2xl overflow-hidden mb-6">
            {inactive.map(user => (
              <div
                key={user.id}
                className="flex items-center gap-4 px-4 py-3 border-b border-white/5 last:border-0 hover:bg-white/[0.03]"
              >
                <div className="flex-1 min-w-0">
                  <p className="font-mono text-sm text-white truncate">{user.email}</p>
                </div>
                <div className="w-40 flex-shrink-0 text-sm text-gray-300 truncate">{user.business_name ?? '—'}</div>
                <div className="w-24 flex-shrink-0">
                  <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${
                    user.subscription_tier === 'chad' ? 'bg-[#F5B84B]/15 text-[#F5B84B] border border-[#F5B84B]/30' :
                    user.subscription_tier === 'gigachad' ? 'bg-[#F5B84B]/25 text-[#F5B84B] border border-[#F5B84B]/50' :
                    'bg-white/5 text-gray-400 border border-white/10'
                  }`}>
                    {user.subscription_tier.toUpperCase()}
                  </span>
                </div>
                <div className="w-32 flex-shrink-0 text-right text-xs text-gray-500">
                  {user.last_active_date ? new Date(user.last_active_date).toISOString().slice(0, 10) : 'Never'}
                </div>
              </div>
            ))}
          </div>
        )}

        <p className="text-xs uppercase tracking-wide text-gray-500 mb-3 mt-6">Noob Users Approaching Reply Limit</p>
        <div className="bg-white/5 border border-white/10 rounded-2xl p-6 text-center">
          <p className="text-white text-sm">Reply usage tracking — available after beta</p>
          <p className="text-gray-500 text-xs mt-1">Will show Noob users at 4/5 AI replies once real review data flows.</p>
        </div>
      </div>
    )
  }

  function renderRevenue() {
    if (revenueLoading) {
      return (
        <div className="flex items-center justify-center py-20">
          <Loader2 size={24} className="text-gray-400 animate-spin" />
        </div>
      )
    }

    if (revenueError) {
      return (
        <div className="bg-white/5 border border-red-500/20 rounded-2xl p-8 text-center">
          <XCircle size={20} className="text-red-400 mx-auto mb-2" />
          <p className="text-red-400 text-sm">{revenueError}</p>
        </div>
      )
    }

    if (!revenueData) return null

    const { mrr, arpu, totalPaying, breakdown, fetchedAt } = revenueData

    return (
      <div>
        {/* Top stat cards */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-6">
          {[
            { label: 'MRR', value: `$${mrr.toLocaleString()}`, gold: true },
            { label: 'Paying Users', value: totalPaying, gold: false },
            { label: 'ARPU', value: `$${arpu}`, gold: false },
            { label: 'Chad Subs', value: breakdown.chad, gold: true },
          ].map(({ label, value, gold }) => (
            <div key={label} className="bg-white/5 border border-white/10 rounded-2xl p-4">
              <p className="text-xs text-gray-500 uppercase tracking-wide mb-1">{label}</p>
              <p className={`text-2xl font-semibold ${gold ? 'text-[#F5B84B]' : 'text-white'}`}>{value}</p>
            </div>
          ))}
        </div>

        {/* Plan breakdown */}
        <div className="bg-white/5 border border-white/10 rounded-2xl overflow-hidden mb-4">
          <div className="px-4 py-3 bg-white/[0.07]">
            <p className="text-xs text-gray-400 uppercase tracking-wide">Plan Breakdown</p>
          </div>
          {[
            { label: 'Noob (Free)', count: null, mrr: 0, note: 'free forever' },
            { label: 'Chad ($30/mo)', count: breakdown.chad, mrr: breakdown.chadMrr, note: null },
            { label: 'GigaChad ($99/mo)', count: breakdown.gigachad, mrr: breakdown.gigachadMrr, note: null },
          ].map(({ label, count, mrr: planMrr, note }, i, arr) => (
            <div
              key={label}
              className={`flex items-center justify-between px-4 py-3 text-sm ${i < arr.length - 1 ? 'border-b border-white/5' : ''}`}
            >
              <span className="text-gray-300">{label}</span>
              <div className="flex items-center gap-6">
                {count !== null && (
                  <span className="text-gray-400 text-xs">{count} sub{count !== 1 ? 's' : ''}</span>
                )}
                {note && <span className="text-gray-500 text-xs italic">{note}</span>}
                <span className={`font-semibold text-sm w-16 text-right ${planMrr > 0 ? 'text-[#F5B84B]' : 'text-gray-500'}`}>
                  {planMrr > 0 ? `$${planMrr}/mo` : '—'}
                </span>
              </div>
            </div>
          ))}
          {/* Total row */}
          <div className="flex items-center justify-between px-4 py-3 bg-white/[0.04] border-t border-white/10">
            <span className="text-white font-medium text-sm">Total MRR</span>
            <span className="text-[#F5B84B] font-bold text-lg">${mrr.toLocaleString()}/mo</span>
          </div>
        </div>

        {/* Last refreshed */}
        <div className="flex items-center justify-between">
          <p className="text-xs text-gray-600">
            Live from Stripe · Last fetched {new Date(fetchedAt).toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' })}
          </p>
          <button
            onClick={() => { setRevenueData(null); setRevenueError(null) }}
            className="text-xs text-gray-500 hover:text-gray-300 transition-colors cursor-pointer"
          >
            Refresh
          </button>
        </div>
      </div>
    )
  }

  function renderHealth() {
    if (healthLoading) {
      return (
        <div className="flex items-center justify-center py-20">
          <Loader2 size={24} className="text-gray-400 animate-spin" />
        </div>
      )
    }

    if (healthError) {
      return (
        <div className="bg-white/5 border border-red-500/20 rounded-2xl p-8 text-center">
          <XCircle size={20} className="text-red-400 mx-auto mb-2" />
          <p className="text-red-400 text-sm">{healthError}</p>
        </div>
      )
    }

    if (!healthData) return null

    const { services, overallStatus, fetchedAt } = healthData

    const SERVICE_DISPLAY: Record<string, { label: string; icon: ReactElement }> = {
      supabase: { label: 'Database', icon: <Database className="w-4 h-4" /> },
      stripe: { label: 'Payments', icon: <CreditCard className="w-4 h-4" /> },
      resend: { label: 'Email Delivery', icon: <Mail className="w-4 h-4" /> },
      anthropic: { label: 'AI Engine', icon: <Zap className="w-4 h-4" /> },
    }

    function statusDot(s: HealthStatus): string {
      if (s === 'ok') return 'bg-[#F5B84B]'
      if (s === 'degraded') return 'bg-[#F59E0B]'
      return 'bg-[#EF4444]'
    }

    function statusLabel(s: HealthStatus): string {
      if (s === 'ok') return 'Operational'
      if (s === 'degraded') return 'Degraded'
      return 'Down'
    }

    const overallLabel =
      overallStatus === 'ok' ? 'All Systems Operational' :
      overallStatus === 'degraded' ? 'Degraded Performance' :
      'Service Disruption'

    const overallDotClass = statusDot(overallStatus)
    const overallTextClass =
      overallStatus === 'ok' ? 'text-[#F5B84B]' :
      overallStatus === 'degraded' ? 'text-[#F59E0B]' :
      'text-[#EF4444]'

    return (
      <div>
        {/* STALE DATA WARNING */}
        {(() => {
          const checkedTimes = services
            .map(s => s.checked_at ? new Date(s.checked_at).getTime() : 0)
            .filter(t => t > 0)
          const mostRecent = checkedTimes.length > 0 ? Math.max(...checkedTimes) : null
          const now = Date.now()
          const minutesStale = mostRecent ? Math.floor((now - mostRecent) / 60000) : null

          if (mostRecent === null) {
            return (
              <div className="mb-4 rounded-lg border border-red-500/40 bg-red-500/10 p-4 text-sm text-red-300">
                <div className="font-medium">No health check data available</div>
                <div className="mt-1 text-xs text-red-300/80">
                  The /api/health endpoint may not be writing to service_health_log. Cards below show fallback values, not real status.
                </div>
              </div>
            )
          }

          if (minutesStale !== null && minutesStale > 15) {
            return (
              <div className="mb-4 rounded-lg border border-amber-500/40 bg-amber-500/10 p-4 text-sm text-amber-300">
                <div className="font-medium">Health checks have not run in {minutesStale} minutes</div>
                <div className="mt-1 text-xs text-amber-300/80">
                  Last check: {new Date(mostRecent).toLocaleString()}. Cards below may show stale data.
                </div>
              </div>
            )
          }

          return null
        })()}
        {/* OVERALL STATUS BANNER */}
        <div className="flex items-center justify-between mb-5 bg-white/[0.03] border border-white/[0.06] rounded-xl px-4 py-3">
          <div className="flex items-center gap-3">
            <span className={`w-2.5 h-2.5 rounded-full ${overallDotClass}`} />
            <span className={`font-medium text-sm ${overallTextClass}`}>{overallLabel}</span>
            <span className="text-xs text-gray-500">
              · Last checked {new Date(fetchedAt).toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' })}
            </span>
          </div>
          <button
            onClick={() => { setHealthData(null); setHealthError(null) }}
            className="text-xs text-gray-500 hover:text-gray-300 transition-colors cursor-pointer flex items-center gap-1"
          >
            <RefreshCw className="w-3 h-3" />
            Refresh
          </button>
        </div>

        {/* SERVICE CARDS — 2×2 grid, tight admin sizing */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mb-5">
          {services.map(svc => {
            const display = SERVICE_DISPLAY[svc.service]
            if (!display) return null
            return (
              <div key={svc.service} className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-4">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-2 text-gray-400">
                    {display.icon}
                    <span className="text-sm font-medium text-white">{display.label}</span>
                  </div>
                  <div className="flex items-center gap-1.5">
                    <span className={`w-2 h-2 rounded-full ${statusDot(svc.status)}`} />
                    <span className={`text-xs font-medium ${
                      svc.status === 'ok' ? 'text-[#F5B84B]' :
                      svc.status === 'degraded' ? 'text-[#F59E0B]' : 'text-[#EF4444]'
                    }`}>{statusLabel(svc.status)}</span>
                  </div>
                </div>
                <div className="flex items-center justify-between text-xs mb-2">
                  <span className="text-gray-500">Response</span>
                  <span className="font-mono text-gray-300">
                    {svc.response_time_ms != null ? `${svc.response_time_ms}ms` : '—'}
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-xs px-2 py-0.5 rounded-full bg-white/5 border border-white/10 text-gray-400">
                    24h: {svc.uptime_24h.toFixed(1)}%
                  </span>
                  <span className="text-xs px-2 py-0.5 rounded-full bg-white/5 border border-white/10 text-gray-400">
                    90d: {svc.uptime_90d.toFixed(1)}%
                  </span>
                </div>
              </div>
            )
          })}
        </div>

        {/* RAW LOG TABLE */}
        <div className="bg-white/5 border border-white/10 rounded-2xl overflow-hidden">
          <div className="px-4 py-3 bg-white/[0.07] flex items-center gap-2">
            <Activity className="w-3.5 h-3.5 text-gray-400" />
            <p className="text-xs text-gray-400 uppercase tracking-wide">Recent Health Checks</p>
          </div>

          {/* Filter row */}
          <div className="px-4 py-3 border-b border-white/5 flex flex-wrap gap-3 items-center">
            <select
              value={logsRange}
              onChange={e => setLogsRange(e.target.value as '1h' | '6h' | '24h' | 'all')}
              className="bg-[#161616] border border-white/15 rounded-lg px-3 py-1.5 text-xs text-white focus:border-[#F5B84B]/60 focus:outline-none transition-colors"
            >
              <option value="1h">Last 1h</option>
              <option value="6h">Last 6h</option>
              <option value="24h">Last 24h</option>
              <option value="all">All time</option>
            </select>
            <select
              value={logsServiceFilter}
              onChange={e => setLogsServiceFilter(e.target.value)}
              className="bg-[#161616] border border-white/15 rounded-lg px-3 py-1.5 text-xs text-white focus:border-[#F5B84B]/60 focus:outline-none transition-colors"
            >
              <option value="all">All services</option>
              <option value="supabase">Supabase</option>
              <option value="stripe">Stripe</option>
              <option value="resend">Resend</option>
              <option value="anthropic">Anthropic</option>
            </select>
            <select
              value={logsStatusFilter}
              onChange={e => setLogsStatusFilter(e.target.value)}
              className="bg-[#161616] border border-white/15 rounded-lg px-3 py-1.5 text-xs text-white focus:border-[#F5B84B]/60 focus:outline-none transition-colors"
            >
              <option value="all">All statuses</option>
              <option value="ok">OK</option>
              <option value="degraded">Degraded</option>
              <option value="down">Down</option>
            </select>
            <select
              value={logsLimit}
              onChange={e => setLogsLimit(Number(e.target.value))}
              className="bg-[#161616] border border-white/15 rounded-lg px-3 py-1.5 text-xs text-white focus:border-[#F5B84B]/60 focus:outline-none transition-colors"
            >
              <option value={50}>50 rows</option>
              <option value={100}>100 rows</option>
              <option value={200}>200 rows</option>
            </select>
            <button
              onClick={() => loadHealthLogs()}
              disabled={logsLoading}
              className="px-3 py-1.5 text-xs bg-[#F5B84B] text-black font-medium rounded-lg hover:bg-[#F5B84B]/90 transition-colors cursor-pointer disabled:opacity-50"
            >
              Refresh
            </button>
          </div>

          {logsLoading && (
            <div className="flex items-center justify-center py-8">
              <Loader2 size={18} className="text-gray-400 animate-spin" />
            </div>
          )}
          {!logsLoading && logsError && (
            <div className="px-4 py-4 flex items-center gap-2 text-sm text-red-400">
              <XCircle size={14} />
              <span>{logsError}</span>
            </div>
          )}
          {!logsLoading && !logsError && logsData && logsData.logs.length === 0 && (
            <p className="px-4 py-8 text-center text-sm text-gray-500">No logs match these filters.</p>
          )}
          {!logsLoading && !logsError && logsData && logsData.logs.length > 0 && (
            <div className="overflow-x-auto">
              <table className="w-full min-w-[640px]">
                <thead>
                  <tr className="border-b border-white/5">
                    <th className="text-left text-xs text-gray-500 uppercase tracking-wide px-4 py-2">Time</th>
                    <th className="text-left text-xs text-gray-500 uppercase tracking-wide px-4 py-2">Service</th>
                    <th className="text-left text-xs text-gray-500 uppercase tracking-wide px-4 py-2">Status</th>
                    <th className="text-right text-xs text-gray-500 uppercase tracking-wide px-4 py-2">Response</th>
                    <th className="text-left text-xs text-gray-500 uppercase tracking-wide px-4 py-2">Error</th>
                  </tr>
                </thead>
                <tbody>
                  {logsData.logs.map((log, i) => {
                    const isLast = i === logsData.logs.length - 1
                    const rtMs = log.response_time_ms
                    const rtColor = rtMs === null ? 'text-gray-500' : rtMs <= 500 ? 'text-green-400' : rtMs <= 2000 ? 'text-[#F5B84B]' : 'text-red-400'
                    const dotColor = log.status === 'ok' ? 'bg-[#16A34A]' : log.status === 'degraded' ? 'bg-[#F5B84B]' : 'bg-[#DC2626]'
                    const textColor = log.status === 'ok' ? 'text-green-500' : log.status === 'degraded' ? 'text-[#F5B84B]' : 'text-[#DC2626]'
                    const statusLabel = log.status === 'ok' ? 'OK' : log.status === 'degraded' ? 'Degraded' : 'Down'
                    const truncErr = log.error_message
                      ? log.error_message.length > 60 ? log.error_message.slice(0, 60) + '…' : log.error_message
                      : null
                    return (
                      <tr key={log.id} className={`hover:bg-white/[0.03] transition-colors ${isLast ? '' : 'border-b border-white/5'}`}>
                        <td className="px-4 py-2 text-xs text-gray-300 whitespace-nowrap" title={log.checked_at}>
                          {timeAgo(log.checked_at)}
                        </td>
                        <td className="px-4 py-2 text-xs text-gray-200">
                          {log.service.charAt(0).toUpperCase() + log.service.slice(1)}
                        </td>
                        <td className="px-4 py-2">
                          <div className="flex items-center gap-1.5">
                            <span className={`w-1.5 h-1.5 rounded-full ${dotColor}`} />
                            <span className={`text-xs font-medium ${textColor}`}>{statusLabel}</span>
                          </div>
                        </td>
                        <td className={`px-4 py-2 text-xs font-mono text-right ${rtColor}`}>
                          {rtMs !== null ? `${rtMs} ms` : '—'}
                        </td>
                        <td className="px-4 py-2 text-xs text-gray-400" title={log.error_message ?? undefined}>
                          {truncErr ?? '—'}
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          )}

          {logsData && (
            <div className="px-4 py-2 border-t border-white/5">
              <p className="text-xs text-gray-600">
                Showing {logsData.logs.length} entries · Range: {logsRange === 'all' ? 'all' : `last ${logsRange}`} · Fetched {timeAgo(logsData.fetchedAt)}
              </p>
            </div>
          )}
        </div>
      </div>
    )
  }

  async function handleTestimonialModeration(id: string, action: 'approve' | 'reject') {
    const prevItem = testimonialsData?.find(t => t.id === id)
    setTestimonialsData(prev => prev ? prev.filter(t => t.id !== id) : prev)
    setTestimonialRowState(prev => new Map(prev).set(id, 'saving'))

    try {
      const res = await fetch(`/api/admin/testimonials/${id}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action }),
      })
      if (!res.ok) throw new Error(await res.text())
      setTestimonialRowState(prev => new Map(prev).set(id, 'saved'))
      setTimeout(() => {
        setTestimonialRowState(prev => new Map(prev).set(id, 'idle'))
      }, 1500)
    } catch (err) {
      console.error('Failed to moderate testimonial:', err)
      if (prevItem) {
        setTestimonialsData(prev => prev ? [...prev, prevItem] : [prevItem])
      }
      setTestimonialRowState(prev => new Map(prev).set(id, 'error'))
      setTimeout(() => {
        setTestimonialRowState(prev => new Map(prev).set(id, 'idle'))
      }, 2500)
    }
  }

  function renderTestimonials() {
    if (testimonialsLoading) {
      return (
        <div className="flex items-center justify-center py-20">
          <Loader2 size={24} className="text-gray-400 animate-spin" />
        </div>
      )
    }

    if (testimonialsError) {
      return (
        <div className="bg-white/5 border border-red-500/20 rounded-2xl p-8 text-center">
          <XCircle size={20} className="text-red-400 mx-auto mb-2" />
          <p className="text-red-400 text-sm">{testimonialsError}</p>
        </div>
      )
    }

    const items = testimonialsData ?? []

    return (
      <div>
        <div className="flex items-center justify-between mb-3">
          <p className="text-xs uppercase tracking-wide text-gray-500">Flagged — Pending Review</p>
          <button
            onClick={() => { setTestimonialsData(null); setTestimonialsError(null) }}
            className="text-xs text-gray-500 hover:text-gray-300 transition-colors cursor-pointer"
          >
            Refresh
          </button>
        </div>

        {items.length === 0 ? (
          <p className="text-gray-500 text-sm py-8 text-center">No flagged testimonials.</p>
        ) : (
          <div className="bg-white/5 border border-white/10 rounded-2xl overflow-hidden">
            {items.map((t, i) => {
              const state = testimonialRowState.get(t.id) ?? 'idle'
              const isLast = i === items.length - 1
              return (
                <div
                  key={t.id}
                  className={`px-4 py-4 border-b border-white/5 hover:bg-white/[0.03] transition-colors ${isLast ? 'border-b-0' : ''}`}
                >
                  <div className="flex items-start justify-between gap-4 mb-2">
                    <div className="min-w-0">
                      <p className="text-sm font-medium text-white">{t.full_name}</p>
                      <span className="text-xs text-[#F5B84B] bg-[#F5B84B]/10 px-2 py-0.5 rounded-full mt-1 inline-block">
                        {t.other_business_type ?? t.business_type}
                      </span>
                    </div>
                    <p className="text-xs text-gray-500 shrink-0">
                      {new Date(t.created_at).toISOString().slice(0, 10)}
                    </p>
                  </div>
                  <p className="text-sm text-gray-300 italic leading-relaxed mb-3">
                    &ldquo;{t.review_text}&rdquo;
                  </p>
                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => handleTestimonialModeration(t.id, 'approve')}
                      disabled={state === 'saving'}
                      className="px-3 py-1.5 text-xs bg-[#F5B84B] text-black font-medium rounded-lg hover:bg-[#F5B84B]/90 transition-colors cursor-pointer disabled:opacity-50"
                    >
                      Approve
                    </button>
                    <button
                      onClick={() => handleTestimonialModeration(t.id, 'reject')}
                      disabled={state === 'saving'}
                      className="px-3 py-1.5 text-xs border border-red-500/40 text-red-400 font-medium rounded-lg hover:bg-red-500/10 transition-colors cursor-pointer disabled:opacity-50"
                    >
                      Reject
                    </button>
                    {state === 'saving' && <Loader2 size={14} className="text-gray-400 animate-spin" />}
                    {state === 'saved' && <Check size={14} className="text-green-400" />}
                    {state === 'error' && <XCircle size={14} className="text-red-400" />}
                  </div>
                </div>
              )
            })}
          </div>
        )}
      </div>
    )
  }

  function renderSuspiciousSignups() {
    if (suspiciousLoading) {
      return (
        <div className="flex items-center justify-center py-20">
          <Loader2 size={24} className="text-gray-400 animate-spin" />
        </div>
      )
    }
    if (suspiciousError) {
      return (
        <div className="bg-white/5 border border-red-500/20 rounded-2xl p-8 text-center">
          <XCircle size={20} className="text-red-400 mx-auto mb-2" />
          <p className="text-red-400 text-sm">{suspiciousError}</p>
        </div>
      )
    }
    const groups = suspiciousData?.groups ?? []
    return (
      <div>
        <div className="flex items-center justify-between mb-3">
          <p className="text-xs uppercase tracking-wide text-gray-500">Flagged IPs — Last 24h</p>
          <button
            onClick={() => { setSuspiciousData(null); setSuspiciousError(null) }}
            className="text-xs text-gray-500 hover:text-gray-300 transition-colors cursor-pointer"
          >
            Refresh
          </button>
        </div>
        {groups.length === 0 ? (
          <p className="text-gray-500 text-sm py-8 text-center">No flagged activity in the last 24 hours.</p>
        ) : (
          <div className="bg-white/5 border border-white/10 rounded-2xl overflow-hidden">
            {groups.map((group, i) => {
              const state = suspiciousReviewState.get(group.ip_address) ?? 'idle'
              const isLast = i === groups.length - 1
              const abandonedCount = group.outcomes.filter(o => o === 'flag_shown_abandoned').length
              const dismissedCount = group.outcomes.filter(o => o === 'flag_dismissed').length
              return (
                <div
                  key={group.ip_address}
                  className={`px-4 py-4 hover:bg-white/[0.03] transition-colors ${isLast ? '' : 'border-b border-white/5'} ${group.reviewed ? 'opacity-50' : ''}`}
                >
                  <div className="flex items-start justify-between gap-4 mb-2">
                    <div className="min-w-0">
                      <p className="font-mono text-sm text-white">{group.ip_address}</p>
                      <p className="text-xs text-gray-500 mt-0.5">
                        {group.count} flagged event{group.count !== 1 ? 's' : ''} · {abandonedCount} abandoned · {dismissedCount} continued
                      </p>
                    </div>
                    <div className="flex items-center gap-2 flex-shrink-0">
                      {group.reviewed ? (
                        <span className="text-xs text-green-400 flex items-center gap-1">
                          <Check size={12} /> Reviewed
                        </span>
                      ) : (
                        <>
                          <button
                            onClick={async () => {
                              setSuspiciousReviewState(m => new Map(m).set(group.ip_address, 'saving'))
                              const res = await fetch('/api/admin/suspicious-signups/review', {
                                method: 'POST',
                                headers: { 'Content-Type': 'application/json' },
                                body: JSON.stringify({ ip_address: group.ip_address }),
                              })
                              if (res.ok) {
                                setSuspiciousData(prev => prev ? {
                                  ...prev,
                                  groups: prev.groups.map(g =>
                                    g.ip_address === group.ip_address ? { ...g, reviewed: true } : g
                                  ),
                                } : prev)
                                setSuspiciousReviewState(m => new Map(m).set(group.ip_address, 'saved'))
                                setTimeout(() => setSuspiciousReviewState(m => { const n = new Map(m); n.delete(group.ip_address); return n }), 1500)
                              } else {
                                setSuspiciousReviewState(m => new Map(m).set(group.ip_address, 'error'))
                                setTimeout(() => setSuspiciousReviewState(m => new Map(m).set(group.ip_address, 'idle')), 2500)
                              }
                            }}
                            disabled={state === 'saving'}
                            className="px-3 py-1.5 text-xs border border-white/20 text-gray-300 font-medium rounded-lg hover:bg-white/5 transition-colors cursor-pointer disabled:opacity-50"
                          >
                            Mark Reviewed
                          </button>
                          {state === 'saving' && <Loader2 size={14} className="text-gray-400 animate-spin" />}
                          {state === 'saved' && <Check size={14} className="text-green-400" />}
                          {state === 'error' && <XCircle size={14} className="text-red-400" />}
                        </>
                      )}
                    </div>
                  </div>
                  <div className="flex flex-wrap gap-1 mb-2">
                    {group.emails.slice(0, 5).map(email => (
                      <span key={email} className="font-mono text-xs bg-white/5 border border-white/10 rounded px-2 py-0.5 text-gray-400">
                        {email}
                      </span>
                    ))}
                    {group.emails.length > 5 && (
                      <span className="text-xs text-gray-600 px-2 py-0.5">+{group.emails.length - 5} more</span>
                    )}
                  </div>
                  <p className="text-xs text-gray-600">
                    First seen {timeAgo(group.first_seen)} · Last seen {timeAgo(group.last_seen)}
                  </p>
                </div>
              )
            })}
          </div>
        )}
        {suspiciousData && (
          <p className="text-xs text-gray-600 mt-3">
            Fetched {timeAgo(suspiciousData.fetchedAt)} · {groups.length} IP{groups.length !== 1 ? 's' : ''} with flagged activity
          </p>
        )}
      </div>
    )
  }

  const renderIpAbuse = () => {
    if (ipAbuseLoading) {
      return (
        <div className="flex items-center justify-center py-12">
          <div className="animate-pulse text-white/60">Loading IP abuse data…</div>
        </div>
      )
    }
    if (ipAbuseError) {
      return (
        <div className="rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-red-300">
          {ipAbuseError}
        </div>
      )
    }
    if (!ipAbuseData || ipAbuseData.groups.length === 0) {
      return (
        <div className="rounded-lg border border-white/[0.08] bg-white/[0.02] p-6 text-white/60">
          No IP rate limit events in the last 7 days.
        </div>
      )
    }

    const handleMarkReviewed = async (ip: string) => {
      setIpAbuseReviewState(prev => new Map(prev).set(ip, 'loading'))
      try {
        const res = await fetch('/api/admin/ip-abuse/review', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ ip_address: ip }),
        })
        if (!res.ok) throw new Error('Review failed')
        setIpAbuseReviewState(prev => new Map(prev).set(ip, 'success'))
        setIpAbuseData(prev => prev ? {
          ...prev,
          groups: prev.groups.map(g => g.ip_address === ip ? { ...g, reviewed: true } : g),
        } : prev)
      } catch {
        setIpAbuseReviewState(prev => new Map(prev).set(ip, 'error'))
      }
    }

    const handleBlock = async (businessId: string, businessName: string) => {
      const key = businessId
      const reasonTemplate = BLOCK_REASON_TEMPLATES.find(t => t.label === 'Rate limit abuse')
      if (!reasonTemplate) {
        alert('Rate limit abuse template missing in block-reasons.ts')
        return
      }
      const confirmed = confirm(`Block ${businessName}?\n\nReason: ${reasonTemplate.label}\n\nThis cancels their Stripe subscription and sends a suspension email. Unblock available in the Blocked tab.`)
      if (!confirmed) return

      setIpAbuseBlockState(prev => new Map(prev).set(key, 'loading'))
      try {
        const res = await fetch('/api/admin/block-business', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ business_id: businessId, reason: reasonTemplate.text }),
        })
        if (!res.ok) {
          const errBody = await res.json().catch(() => ({}))
          throw new Error(errBody.error || 'Block failed')
        }
        setIpAbuseBlockState(prev => new Map(prev).set(key, 'success'))
      } catch (e) {
        const msg = e instanceof Error ? e.message : 'Block failed'
        setIpAbuseBlockState(prev => new Map(prev).set(key, 'error'))
        alert(`Block failed: ${msg}`)
      }
    }

    return (
      <div className="space-y-4">
        <div className="text-sm text-white/60">
          {ipAbuseData.groups.length} IP{ipAbuseData.groups.length === 1 ? '' : 's'} hit the rate limit in the last 7 days.
        </div>
        {ipAbuseData.groups.map(group => {
          const reviewState = ipAbuseReviewState.get(group.ip_address)
          return (
            <div
              key={group.ip_address}
              className={`rounded-lg border border-white/[0.08] bg-white/[0.04] p-5 ${group.reviewed ? 'opacity-50' : ''}`}
            >
              <div className="flex items-start justify-between gap-4">
                <div>
                  <div className="font-mono text-sm text-white">{group.ip_address}</div>
                  <div className="mt-1 text-xs text-white/60">
                    {group.total_hits} rate-limit hit{group.total_hits === 1 ? '' : 's'}
                    {' · '}
                    {group.hourly_hits} hourly, {group.daily_hits} daily
                    {' · '}
                    first {timeAgo(group.first_seen)}, last {timeAgo(group.last_seen)}
                  </div>
                  {group.signups_from_ip_24h > 0 && (
                    <div className="mt-1 text-xs text-amber-300/80">
                      ⚠ {group.signups_from_ip_24h} signup{group.signups_from_ip_24h === 1 ? '' : 's'} from this IP in last 24h
                    </div>
                  )}
                </div>
                <button
                  onClick={() => handleMarkReviewed(group.ip_address)}
                  disabled={group.reviewed || reviewState === 'loading'}
                  className="rounded border border-white/[0.12] px-3 py-1.5 text-xs text-white/80 hover:bg-white/[0.06] disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {reviewState === 'loading' ? 'Marking…' :
                   group.reviewed ? 'Reviewed ✓' :
                   reviewState === 'error' ? 'Retry' :
                   'Mark Reviewed'}
                </button>
              </div>

              {group.businesses.length > 0 && (
                <div className="mt-4 space-y-2">
                  <div className="text-xs uppercase tracking-wider text-white/40">Associated businesses</div>
                  {group.businesses.map(biz => {
                    const blockState = ipAbuseBlockState.get(biz.id)
                    const riskColor =
                      biz.risk === 'red' ? 'bg-red-500' :
                      biz.risk === 'green' ? 'bg-emerald-500' :
                      'bg-amber-400'
                    const riskTitle =
                      biz.risk === 'red' ? 'High risk — recommend block' :
                      biz.risk === 'green' ? 'Low risk — likely legitimate, contact before blocking' :
                      'Medium risk — review context before deciding'
                    const tierBadgeColor =
                      biz.tier === 'gigachad' ? 'bg-[#F5B84B]/15 text-[#F5B84B] border-[#F5B84B]/30' :
                      biz.tier === 'chad' ? 'bg-blue-500/15 text-blue-300 border-blue-500/30' :
                      biz.tier === 'lifetime' ? 'bg-purple-500/15 text-purple-300 border-purple-500/30' :
                      'bg-white/[0.06] text-white/60 border-white/[0.10]'
                    return (
                      <div key={biz.id} className="rounded border border-white/[0.06] bg-white/[0.02] px-3 py-3">
                        <div className="flex items-start justify-between gap-3">
                          <div className="flex-1 min-w-0">
                            <div className="flex items-center gap-2 flex-wrap">
                              <span
                                className={`inline-block h-2.5 w-2.5 rounded-full ${riskColor}`}
                                title={riskTitle}
                              />
                              <div className="text-sm text-white">{biz.name}</div>
                              <span className={`inline-block rounded border px-1.5 py-0.5 text-[10px] uppercase tracking-wider ${tierBadgeColor}`}>
                                {biz.tier}
                              </span>
                            </div>
                            <div className="mt-1.5 text-xs text-white/50">
                              Signed up {biz.account_age_days === 0 ? 'today' : `${biz.account_age_days} day${biz.account_age_days === 1 ? '' : 's'} ago`}
                              {biz.signed_up_from_this_ip && (
                                <span className="text-amber-300/80"> · from this IP</span>
                              )}
                            </div>
                            <div className="mt-0.5 text-xs text-white/50">
                              {biz.ai_replies_30d} AI repl{biz.ai_replies_30d === 1 ? 'y' : 'ies'} (last 30d) · {biz.hits} rate-limit hit{biz.hits === 1 ? '' : 's'}
                            </div>
                          </div>
                          <button
                            onClick={() => handleBlock(biz.id, biz.name)}
                            disabled={blockState === 'loading' || blockState === 'success'}
                            className="shrink-0 rounded border border-red-500/40 bg-red-500/10 px-3 py-1.5 text-xs text-red-300 hover:bg-red-500/20 disabled:opacity-50 disabled:cursor-not-allowed"
                          >
                            {blockState === 'loading' ? 'Blocking…' :
                             blockState === 'success' ? 'Blocked ✓' :
                             blockState === 'error' ? 'Retry block' :
                             'Block business'}
                          </button>
                        </div>
                      </div>
                    )
                  })}
                </div>
              )}
            </div>
          )
        })}
      </div>
    )
  }

  const renderErrors = () => {
    const levelDotClass = (lvl: string) => {
      if (lvl === 'fatal') return 'bg-red-500'
      if (lvl === 'error') return 'bg-red-400'
      if (lvl === 'warning') return 'bg-amber-400'
      if (lvl === 'info') return 'bg-blue-400'
      return 'bg-gray-500'
    }

    return (
      <div>
        {/* Filter row */}
        <div className="flex flex-wrap gap-3 items-center justify-between mb-4">
          <div className="flex flex-wrap gap-3 items-center">
            <select
              value={errorsStatsPeriod}
              onChange={e => setErrorsStatsPeriod(e.target.value as '1h' | '24h' | '7d' | '14d' | '30d')}
              className="bg-[#161616] border border-white/15 rounded-lg px-3 py-1.5 text-xs text-white focus:border-[#F5B84B]/60 focus:outline-none transition-colors"
            >
              <option value="1h">Last 1h</option>
              <option value="24h">Last 24h</option>
              <option value="7d">Last 7d</option>
              <option value="14d">Last 14d</option>
              <option value="30d">Last 30d</option>
            </select>
            <select
              value={errorsLevel}
              onChange={e => setErrorsLevel(e.target.value as 'all' | 'error' | 'warning' | 'info' | 'fatal')}
              className="bg-[#161616] border border-white/15 rounded-lg px-3 py-1.5 text-xs text-white focus:border-[#F5B84B]/60 focus:outline-none transition-colors"
            >
              <option value="all">All levels</option>
              <option value="fatal">Fatal</option>
              <option value="error">Error</option>
              <option value="warning">Warning</option>
              <option value="info">Info</option>
            </select>
          </div>
          <button
            onClick={() => loadErrors()}
            disabled={errorsLoading}
            className="px-3 py-1.5 text-xs bg-[#F5B84B] text-black font-medium rounded-lg hover:bg-[#F5B84B]/90 transition-colors cursor-pointer disabled:opacity-50 flex items-center gap-1"
          >
            {errorsLoading
              ? <Loader2 size={12} className="animate-spin" />
              : <RefreshCw size={12} />
            }
            Refresh
          </button>
        </div>

        {/* Banners */}
        {errorsError && (
          <div className="mb-4 rounded-lg border border-red-500/40 bg-red-500/10 p-4 text-sm text-red-300">
            Sentry unreachable: {errorsError}
          </div>
        )}
        {!errorsError && errorsData && errorsData.issues.length === 0 && (
          <div className="mb-4 rounded-lg border border-emerald-500/40 bg-emerald-500/10 p-4 text-sm text-emerald-300">
            No errors in this window — Sentry connected, no issues to show
          </div>
        )}
        {!errorsError && !errorsData && !errorsLoading && (
          <div className="flex items-center justify-center py-20">
            <Loader2 size={24} className="text-gray-400 animate-spin" />
          </div>
        )}

        {/* Issue list */}
        {errorsData && errorsData.issues.length > 0 && (
          <div className="bg-white/5 border border-white/10 rounded-2xl overflow-hidden">
            {errorsData.issues.map((issue, i) => {
              const isLast = i === errorsData.issues.length - 1
              const displayTitle = issue.title || issue.metadataValue || '(unknown error)'
              return (
                <div
                  key={issue.id}
                  className={`flex items-start gap-3 px-4 py-4 hover:bg-white/[0.03] transition-colors ${isLast ? '' : 'border-b border-white/5'}`}
                >
                  <span
                    className={`mt-1.5 h-2.5 w-2.5 flex-shrink-0 rounded-full ${levelDotClass(issue.level)}`}
                    title={issue.level}
                  />
                  <div className="flex-1 min-w-0">
                    <p className="text-sm text-white truncate" title={displayTitle}>{displayTitle}</p>
                    {issue.culprit && (
                      <p className="text-xs text-gray-500 mt-0.5 truncate font-mono">{issue.culprit}</p>
                    )}
                    <p className="text-xs text-gray-600 mt-0.5">Last seen {timeAgo(issue.lastSeen || new Date().toISOString())}</p>
                  </div>
                  <div className="flex items-center gap-3 flex-shrink-0">
                    <span className="text-xs bg-white/5 border border-white/10 rounded px-2 py-0.5 text-gray-400">
                      {issue.count} {String(issue.count) === '1' ? 'event' : 'events'}
                    </span>
                    <a
                      href={issue.permalink}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-xs text-[#F5B84B] hover:text-[#F5B84B]/80 transition-colors"
                    >
                      Open ↗
                    </a>
                  </div>
                </div>
              )
            })}
          </div>
        )}

        {/* Footer */}
        {errorsData && (
          <p className="text-xs text-gray-600 mt-3">
            Showing {errorsData.count} unresolved issues · Fetched {timeAgo(errorsData.fetchedAt)}
          </p>
        )}
      </div>
    )
  }

  return (
    <div>
      <div className="flex border-b border-white/10 mb-6 overflow-x-auto scrollbar-none">
        {TABS.map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`px-4 py-2 text-sm font-medium cursor-pointer transition whitespace-nowrap flex-shrink-0 ${
              activeTab === tab.id
                ? 'text-white border-b-2 border-[#F5B84B]'
                : 'text-gray-400 hover:text-gray-200'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {activeTab === 'overview' && renderOverview()}
      {activeTab === 'customers' && renderCustomers()}
      {activeTab === 'tier_movements' && renderTierMovements()}
      {activeTab === 'at_risk' && renderAtRisk()}
      {activeTab === 'revenue' && renderRevenue()}
      {activeTab === 'health' && renderHealth()}
      {activeTab === 'testimonials' && renderTestimonials()}
      {activeTab === 'blocked' && (
        <div className="space-y-8">
          <section className="rounded-lg border border-white/10 bg-zinc-900/30 p-6">
            <h3 className="text-white font-semibold mb-1">Block a business</h3>
            <p className="text-sm text-gray-500 mb-4">
              This cancels their Stripe subscription immediately with no refund.
              Block notice email + appeal flow ship Day 55.
            </p>
            <div className="space-y-3">
              <label className="block text-xs text-gray-400 mb-1">Business</label>
              <select
                value={blockPickerBusinessId}
                onChange={(e) => setBlockPickerBusinessId(e.target.value)}
                disabled={blockPickerSubmitting}
                className="w-full bg-[#161616] border border-white/15 rounded-lg px-3 py-1.5 text-sm text-white focus:border-[#F5B84B]/60 focus:outline-none transition-colors disabled:opacity-50"
              >
                <option value="">Select a business…</option>
                {users
                  .filter(u => u.business_id && !u.is_blocked)
                  .map(u => (
                    <option key={u.business_id} value={u.business_id!}>
                      {u.business_name ?? '(no name)'} — {u.email} — {u.subscription_tier}
                    </option>
                  ))}
              </select>

              <label className="block text-xs text-gray-400 mb-1 mt-3">Reason template (optional)</label>
              <select
                value=""
                onChange={(e) => {
                  const tpl = BLOCK_REASON_TEMPLATES.find(t => t.label === e.target.value)
                  if (tpl) setBlockPickerReason(tpl.text)
                }}
                disabled={blockPickerSubmitting}
                className="w-full bg-[#161616] border border-white/15 rounded-lg px-3 py-1.5 text-sm text-white focus:border-[#F5B84B]/60 focus:outline-none transition-colors disabled:opacity-50"
              >
                <option value="">— Pick a template to autofill —</option>
                {BLOCK_REASON_TEMPLATES.map(t => (
                  <option key={t.label} value={t.label}>{t.label}</option>
                ))}
              </select>

              <label className="block text-xs text-gray-400 mb-1 mt-3">Reason (5–500 chars)</label>
              <textarea
                value={blockPickerReason}
                onChange={(e) => setBlockPickerReason(e.target.value)}
                disabled={blockPickerSubmitting}
                rows={4}
                maxLength={500}
                placeholder="Why this business is being blocked. Shown internally and in the Day-55 appeal email."
                className="w-full bg-[#161616] border border-white/15 rounded-lg px-3 py-2 text-sm text-white resize-none focus:border-[#F5B84B]/60 focus:outline-none transition-colors placeholder:text-gray-600 disabled:opacity-50"
              />

              {blockPickerError && (
                <p className="text-red-400 text-sm">{blockPickerError}</p>
              )}

              <div className="flex justify-end">
                <button
                  onClick={async () => {
                    if (!blockPickerBusinessId) {
                      setBlockPickerError('Pick a business')
                      return
                    }
                    if (blockPickerReason.trim().length < 5) {
                      setBlockPickerError('Reason must be at least 5 characters')
                      return
                    }
                    setBlockPickerError(null)
                    setBlockPickerSubmitting(true)
                    const res = await fetch('/api/admin/block-business', {
                      method: 'POST',
                      headers: { 'Content-Type': 'application/json' },
                      body: JSON.stringify({
                        business_id: blockPickerBusinessId,
                        reason: blockPickerReason.trim(),
                      }),
                    })
                    setBlockPickerSubmitting(false)
                    if (res.ok) {
                      const json = await res.json().catch(() => ({} as { blocked_id?: string }))
                      const realBlockedId = json.blocked_id
                      if (!realBlockedId) {
                        setBlockPickerError('Blocked, but reload to see it in the list below.')
                        setUsers(arr => arr.map(u =>
                          u.business_id === blockPickerBusinessId
                            ? { ...u, is_blocked: true, risk_level: 'red', subscription_status: 'canceled' }
                            : u
                        ))
                        setBlockPickerBusinessId('')
                        setBlockPickerReason('')
                        setBlockPickerSubmitting(false)
                        return
                      }
                      const targetUser = users.find(u => u.business_id === blockPickerBusinessId)
                      setUsers(arr => arr.map(u =>
                        u.business_id === blockPickerBusinessId
                          ? { ...u, is_blocked: true, risk_level: 'red', subscription_status: 'canceled' }
                          : u
                      ))
                      if (targetUser) {
                        setBlockedList(prev => [{
                          id: realBlockedId,
                          business_id: blockPickerBusinessId,
                          business_name: targetUser.business_name ?? '(no name)',
                          subscription_tier_at_block: targetUser.subscription_tier,
                          reason: blockPickerReason.trim(),
                          blocked_at: new Date().toISOString(),
                          blocked_by_email: '(you, this session)',
                        }, ...prev])
                      }
                      setBlockPickerBusinessId('')
                      setBlockPickerReason('')
                    } else {
                      const err = await res.json().catch(() => ({}))
                      setBlockPickerError(err.error ?? 'Block failed')
                    }
                  }}
                  disabled={blockPickerSubmitting || !blockPickerBusinessId || blockPickerReason.trim().length < 5}
                  className="px-3 py-1.5 text-xs bg-red-600 text-white font-medium rounded-lg hover:bg-red-700 transition-colors cursor-pointer disabled:opacity-50"
                >
                  {blockPickerSubmitting ? 'Blocking…' : 'Block business'}
                </button>
              </div>
            </div>
          </section>

          <section>
            <h3 className="text-white font-semibold mb-3">Currently blocked ({blockedList.length})</h3>
            {blockedList.length === 0 ? (
              <div className="rounded-lg border border-white/10 bg-zinc-900/30 p-8 text-center">
                <p className="text-gray-400 text-sm">No blocked businesses.</p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="min-w-[800px] w-full text-sm">
                  <thead>
                    <tr className="text-left text-xs uppercase tracking-wider text-gray-500 border-b border-white/10">
                      <th className="py-2 pr-4">Business</th>
                      <th className="py-2 pr-4">Tier at block</th>
                      <th className="py-2 pr-4">Reason</th>
                      <th className="py-2 pr-4">Blocked</th>
                      <th className="py-2 pr-4">By</th>
                      <th className="py-2 pr-4">Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {blockedList.map(b => (
                      <tr key={b.id} className="border-b border-white/5">
                        <td className="py-2 pr-4 text-white">{b.business_name}</td>
                        <td className="py-2 pr-4 text-gray-400">{b.subscription_tier_at_block}</td>
                        <td className="py-2 pr-4 text-gray-300 max-w-xs truncate" title={b.reason}>{b.reason}</td>
                        <td className="py-2 pr-4 text-gray-500 text-xs">{new Date(b.blocked_at).toLocaleString()}</td>
                        <td className="py-2 pr-4 text-gray-500 text-xs">{b.blocked_by_email}</td>
                        <td className="py-2 pr-4">
                          <button
                            onClick={async () => {
                              if (!confirm(`Unblock ${b.business_name}? They'll regain dashboard access. Their Stripe subscription was cancelled and is NOT auto-restored — they'll need to resubscribe.`)) return
                              const res = await fetch('/api/admin/unblock-business', {
                                method: 'POST',
                                headers: { 'Content-Type': 'application/json' },
                                body: JSON.stringify({ blocked_id: b.id }),
                              })
                              if (res.ok) {
                                setBlockedList(prev => prev.filter(row => row.id !== b.id))
                                setUsers(arr => arr.map(u =>
                                  u.business_id === b.business_id
                                    ? { ...u, is_blocked: false, risk_level: 'green', subscription_status: 'inactive' }
                                    : u
                                ))
                              } else {
                                const err = await res.json().catch(() => ({}))
                                alert('Unblock failed: ' + (err.error ?? 'unknown'))
                              }
                            }}
                            className="text-emerald-400 hover:text-emerald-300 text-xs font-medium cursor-pointer"
                          >
                            Unblock
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
            <p className="text-xs text-gray-600 mt-3">
              Admin can unblock directly above. Appeal-approval unblock (for blocked users to request review) ships Day 55.
            </p>
          </section>
        </div>
      )}
      {activeTab === 'suspicious_signups' && renderSuspiciousSignups()}
      {activeTab === 'ip_abuse' && renderIpAbuse()}
      {activeTab === 'errors' && renderErrors()}
      {activeTab === 'outreach' && <OutreachTab />}
      {activeTab === 'appeals' && (
        <div>
          {appealModal && (
            <div className="fixed inset-0 bg-black/60 z-50 flex items-center justify-center px-4">
              <div className="bg-zinc-900 border border-white/10 rounded-lg max-w-lg w-full p-6">
                <div className="flex items-start justify-between mb-4">
                  <div>
                    <h3 className="text-white font-semibold">{appealModal.business_name}</h3>
                    <p className="text-xs text-gray-500 mt-0.5">{appealModal.submitter_email} · {new Date(appealModal.submitted_at).toLocaleString()}</p>
                  </div>
                  <button onClick={() => { setAppealModal(null); setDecisionNote(''); setDecisionError(null) }} className="text-gray-500 hover:text-white text-xl leading-none cursor-pointer">×</button>
                </div>
                <p className="text-xs text-gray-500 uppercase tracking-wider mb-2">Appeal message</p>
                <div className="bg-white/5 rounded-lg px-4 py-3 mb-4 max-h-40 overflow-y-auto">
                  <p className="text-sm text-gray-300 leading-relaxed whitespace-pre-wrap">{appealModal.message}</p>
                </div>
                <label className="block text-xs text-gray-400 mb-1">Decision note (optional — shown to customer)</label>
                <textarea
                  value={decisionNote}
                  onChange={e => setDecisionNote(e.target.value)}
                  disabled={decidingAppeal}
                  rows={3}
                  maxLength={500}
                  placeholder="Reason for this decision…"
                  className="w-full bg-[#161616] border border-white/15 rounded-lg px-3 py-2 text-sm text-white resize-none focus:border-[#F5B84B]/60 focus:outline-none transition-colors placeholder:text-gray-600 disabled:opacity-50 mb-3"
                />
                {decisionError && <p className="text-red-400 text-sm mb-3">{decisionError}</p>}
                <div className="flex justify-end gap-2">
                  <button
                    onClick={async () => {
                      setDecidingAppeal(true)
                      setDecisionError(null)
                      const res = await fetch('/api/admin/appeal-decide', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ appeal_id: appealModal.id, action: 'deny', note: decisionNote.trim() || undefined }),
                      })
                      setDecidingAppeal(false)
                      if (res.ok) {
                        setAppeals(prev => prev.filter(a => a.id !== appealModal.id))
                        setAppealModal(null)
                        setDecisionNote('')
                      } else {
                        const err = await res.json().catch(() => ({}))
                        setDecisionError(err.error ?? 'Request failed')
                      }
                    }}
                    disabled={decidingAppeal}
                    className="px-3 py-1.5 text-xs border border-red-500/40 text-red-400 font-medium rounded-lg hover:bg-red-500/10 transition-colors cursor-pointer disabled:opacity-50"
                  >
                    {decidingAppeal ? 'Processing…' : 'Deny'}
                  </button>
                  <button
                    onClick={async () => {
                      setDecidingAppeal(true)
                      setDecisionError(null)
                      const res = await fetch('/api/admin/appeal-decide', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ appeal_id: appealModal.id, action: 'approve', note: decisionNote.trim() || undefined }),
                      })
                      setDecidingAppeal(false)
                      if (res.ok) {
                        setAppeals(prev => prev.filter(a => a.id !== appealModal.id))
                        setUsers(arr => arr.map(u =>
                          u.business_id === appealModal.business_id
                            ? { ...u, is_blocked: false, risk_level: 'green', subscription_status: 'inactive' }
                            : u
                        ))
                        setBlockedList(prev => prev.filter(b => b.business_id !== appealModal.business_id))
                        setAppealModal(null)
                        setDecisionNote('')
                      } else {
                        const err = await res.json().catch(() => ({}))
                        setDecisionError(err.error ?? 'Request failed')
                      }
                    }}
                    disabled={decidingAppeal}
                    className="px-3 py-1.5 text-xs bg-[#F5B84B] text-black font-medium rounded-lg hover:bg-[#F5B84B]/90 transition-colors cursor-pointer disabled:opacity-50"
                  >
                    {decidingAppeal ? 'Processing…' : 'Approve'}
                  </button>
                </div>
              </div>
            </div>
          )}

          {appeals.length === 0 ? (
            <div className="rounded-lg border border-white/10 bg-zinc-900/30 p-8 text-center">
              <p className="text-gray-400 text-sm">No pending appeals.</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="min-w-[800px] w-full text-sm">
                <thead>
                  <tr className="text-left text-xs uppercase tracking-wider text-gray-500 border-b border-white/10">
                    <th className="py-2 pr-4">Business</th>
                    <th className="py-2 pr-4">Submitter</th>
                    <th className="py-2 pr-4">Submitted</th>
                    <th className="py-2 pr-4">Message</th>
                    <th className="py-2 pr-4">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {appeals.map(a => (
                    <tr key={a.id} className="border-b border-white/5 hover:bg-white/[0.02]">
                      <td className="py-3 pr-4 text-white">{a.business_name}</td>
                      <td className="py-3 pr-4 text-gray-400 font-mono text-xs">{a.submitter_email}</td>
                      <td className="py-3 pr-4 text-gray-500 text-xs">{new Date(a.submitted_at).toLocaleString()}</td>
                      <td className="py-3 pr-4 text-gray-300 max-w-xs">
                        <span title={a.message}>
                          {a.message.length > 80 ? a.message.slice(0, 80) + '…' : a.message}
                        </span>
                      </td>
                      <td className="py-3 pr-4">
                        <button
                          onClick={() => { setAppealModal(a); setDecisionNote(''); setDecisionError(null) }}
                          className="text-[#F5B84B] hover:text-[#F5B84B]/80 text-xs font-medium cursor-pointer"
                        >
                          View
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
