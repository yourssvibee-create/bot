'use client'

import { useState, useEffect } from 'react'
import { useRouter, useSearchParams } from 'next/navigation'
import { Loader2, Lock, Eye, EyeOff } from 'lucide-react'
import { createClient } from '@/lib/supabase/client'
import GlobeToggle from '@/components/ui/GlobeToggle'
import ServiceOutageBanner from '@/components/ui/ServiceOutageBanner'
import ReferralShareCard from '@/components/refer/ReferralShareCard'
import { discountPercentForReferrals } from '@/lib/referrals'

type BusinessType = 'salon' | 'restaurant' | 'gym' | 'dentist' | 'other'
type SubscriptionTier = 'noob' | 'chad' | 'gigachad' | 'lifetime'
type SaveStatus = 'idle' | 'saving' | 'saved' | 'error'

interface Props {
  userId: string
  businessId: string
  email: string
  hasPassword: boolean
  businessName: string
  businessType: string
  subscriptionTier: string
  emailAlertsEnabled: boolean
  emailAlertFilter: string
  emailDigestPreference: string
  emailDigestTime: string
  emailDigestDay: string
  emailMonthlyReport: boolean
  referralCode: string
  successfulReferrals: number
  gbpConnectedAt: string | null
  gbpLocationName: string | null
  gbpHasToken: boolean
  role: 'owner' | 'member'
}

const TIER_LABELS: Record<SubscriptionTier, string> = {
  noob: 'Noob',
  chad: 'Chad',
  gigachad: 'GigaChad',
  lifetime: 'Lifetime Deal',
}

const TIER_BENEFITS: Record<SubscriptionTier, string> = {
  noob: '10 reviews/month, 5 AI replies/month, Google reviews only',
  chad: 'Unlimited reviews & AI replies, Google + Facebook + Trustpilot, email alerts',
  gigachad:
    'Everything in Chad, plus SMS alerts, team accounts, competitor tracking, AI auto-reply',
  lifetime: 'Unlimited reviews & 50 AI replies/month, Google + Facebook + Trustpilot, email alerts',
}

const BUSINESS_TYPES: { label: string; value: BusinessType }[] = [
  { label: 'Salon', value: 'salon' },
  { label: 'Restaurant', value: 'restaurant' },
  { label: 'Gym', value: 'gym' },
  { label: 'Dentist', value: 'dentist' },
  { label: 'Other', value: 'other' },
]

function isValidTier(value: string): value is SubscriptionTier {
  return value === 'noob' || value === 'chad' || value === 'gigachad' || value === 'lifetime'
}

function isValidBusinessType(value: string): value is BusinessType {
  return ['salon', 'restaurant', 'gym', 'dentist', 'other'].includes(value)
}

function businessTypeToSearchTerm(value: BusinessType): string {
  return value === 'other' ? '' : value
}

export default function SettingsClient({
  userId,
  businessId,
  email,
  hasPassword,
  businessName: initialBusinessName,
  businessType: initialBusinessType,
  subscriptionTier,
  emailAlertsEnabled: initialEmailAlerts,
  emailAlertFilter: initialAlertFilter,
  emailDigestPreference: initialDigestPref,
  emailDigestTime: initialDigestTime,
  emailDigestDay: initialDigestDay,
  emailMonthlyReport: initialEmailMonthlyReport,
  referralCode,
  successfulReferrals,
  gbpConnectedAt,
  gbpLocationName,
  gbpHasToken,
  role,
}: Props) {
  const supabase = createClient()

  // Card 1: Business Info
  const [businessName, setBusinessName] = useState(initialBusinessName)
  const [businessType, setBusinessType] = useState<BusinessType>(
    isValidBusinessType(initialBusinessType) ? initialBusinessType : 'other'
  )
  const [bizStatus, setBizStatus] = useState<SaveStatus>('idle')
  const [bizError, setBizError] = useState('')

  // Card: Google Business Profile
  const [confirmingDisconnect, setConfirmingDisconnect] = useState(false)
  const [disconnecting, setDisconnecting] = useState(false)
  const [disconnectError, setDisconnectError] = useState<string | null>(null)
  const [retrying, setRetrying] = useState(false)
  const [retryError, setRetryError] = useState<string | null>(null)

  // Card 2: Password
  const [newPassword, setNewPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [pwStatus, setPwStatus] = useState<SaveStatus>('idle')
  const [pwError, setPwError] = useState('')
  const [showNewPassword, setShowNewPassword] = useState(false)
  const [showConfirmPassword, setShowConfirmPassword] = useState(false)

  // Card 3: Notifications
  const [emailAlerts, setEmailAlerts] = useState(initialEmailAlerts)
  const [toggleStatus, setToggleStatus] = useState<SaveStatus>('idle')
  const [alertAllReviews, setAlertAllReviews] = useState(initialAlertFilter === 'all')
  const [alertPrefStatus, setAlertPrefStatus] = useState<SaveStatus>('idle')
  const [digestPref, setDigestPref] = useState(initialDigestPref)
  const [digestTime, setDigestTime] = useState(initialDigestTime)
  const [digestDay, setDigestDay] = useState(initialDigestDay)
  const [digestStatus, setDigestStatus] = useState<SaveStatus>('idle')

  const tier: SubscriptionTier = isValidTier(subscriptionTier) ? subscriptionTier : 'noob'
  const isOwner = role === 'owner'

  const router = useRouter()
  const searchParams = useSearchParams()
  const [managingBilling, setManagingBilling] = useState(false)
  const [billingError, setBillingError] = useState<string | null>(null)
  const [showUpgradedBanner, setShowUpgradedBanner] = useState(false)
  const [billingInterval, setBillingInterval] = useState<'monthly' | 'annual'>('annual')
  const [loadingTier, setLoadingTier] = useState<'chad' | 'gigachad' | null>(null)
  const [showUpgradeFromLifetime, setShowUpgradeFromLifetime] = useState(false)

  useEffect(() => {
    if (searchParams.get('upgraded') === 'true') {
      setShowUpgradedBanner(true)
      const timer = setTimeout(() => {
        setShowUpgradedBanner(false)
        router.replace('/settings')
      }, 5000)
      return () => clearTimeout(timer)
    }
  }, [searchParams, router])

  // QR Code card (GigaChad only)
  const [qrLoading, setQrLoading] = useState(false)

  // Monthly Report Card (GigaChad only)
  const [monthlyReport, setMonthlyReport] = useState(initialEmailMonthlyReport)
  const [monthlyReportStatus, setMonthlyReportStatus] = useState<SaveStatus>('idle')

  // Card 5: Team (GigaChad only)
  const [members, setMembers] = useState<{ id: string; user_id: string; email: string; role: string; joined_at: string }[] | null>(null)
  const [pendingInvites, setPendingInvites] = useState<{ id: string; email: string; created_at: string; expires_at: string }[] | null>(null)
  const [inviteEmail, setInviteEmail] = useState('')
  const [inviteSubmitting, setInviteSubmitting] = useState(false)
  const [inviteError, setInviteError] = useState<string | null>(null)
  const [actionError, setActionError] = useState<string | null>(null)
  const [actionLoading, setActionLoading] = useState<{ type: 'revoke' | 'remove'; id: string } | null>(null)

  // Card 6: Competitors (GigaChad only)
  const [competitors, setCompetitors] = useState<{ id: string; name: string | null; rating: number | null; reviewCount: number | null }[] | null>(null)
  const [searchQuery, setSearchQuery] = useState(businessTypeToSearchTerm(businessType))
  const [searchResults, setSearchResults] = useState<{ placeId: string; name: string; address: string }[] | null>(null)
  const [searching, setSearching] = useState(false)
  const [adding, setAdding] = useState<string | null>(null)
  const [removingCompetitorId, setRemovingCompetitorId] = useState<string | null>(null)
  const [competitorSearchError, setCompetitorSearchError] = useState<string | null>(null)
  const [competitorActionError, setCompetitorActionError] = useState<string | null>(null)

  useEffect(() => {
    if (tier !== 'gigachad') return

    async function loadTeamData() {
      const { data: rawMembers } = await supabase
        .from('business_members')
        .select('id, user_id, role, joined_at')
        .eq('business_id', businessId)
        .order('joined_at', { ascending: true })

      const memberRows = (rawMembers ?? []) as { id: string; user_id: string; role: string; joined_at: string }[]
      const userIds = memberRows.map((m) => m.user_id)

      const { data: rawUsers } = userIds.length > 0
        ? await supabase.from('users').select('id, email').in('id', userIds)
        : { data: [] as { id: string; email: string }[] }

      const emailMap: Record<string, string> = { [userId]: email }
      for (const u of (rawUsers ?? []) as { id: string; email: string }[]) {
        if (u.email) emailMap[u.id] = u.email
      }

      setMembers(
        memberRows.map((m) => ({
          id: m.id,
          user_id: m.user_id,
          email: emailMap[m.user_id] ?? m.user_id,
          role: m.role,
          joined_at: m.joined_at,
        }))
      )

      const { data: rawInvites } = await supabase
        .from('team_invites')
        .select('id, email, created_at, expires_at')
        .eq('business_id', businessId)
        .eq('status', 'pending')
        .order('created_at', { ascending: false })

      setPendingInvites(
        ((rawInvites ?? []) as { id: string; email: string; created_at: string; expires_at: string }[]).map((i) => ({
          id: i.id,
          email: i.email,
          created_at: i.created_at,
          expires_at: i.expires_at,
        }))
      )
    }

    void loadTeamData()
  }, [tier, businessId, userId, email]) // supabase is a stable client instance

  async function handleInvite() {
    setInviteError(null)
    setInviteSubmitting(true)
    try {
      const res = await fetch('/api/team/invite', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: inviteEmail.trim() }),
      })
      const data = await res.json()
      if (!res.ok) {
        setInviteError((data as { error?: string }).error ?? 'Failed to send invite.')
        return
      }
      const inv = data as { inviteId: string; email: string; expiresAt: string }
      setInviteEmail('')
      setPendingInvites((prev) => [
        { id: inv.inviteId, email: inv.email, created_at: new Date().toISOString(), expires_at: inv.expiresAt },
        ...(prev ?? []),
      ])
    } catch {
      setInviteError('Network error. Please try again.')
    } finally {
      setInviteSubmitting(false)
    }
  }

  async function handleRevoke(inviteId: string) {
    setActionError(null)
    setActionLoading({ type: 'revoke', id: inviteId })
    try {
      const res = await fetch('/api/team/revoke', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ inviteId }),
      })
      const data = await res.json()
      if (!res.ok) {
        setActionError((data as { error?: string }).error ?? 'Failed to revoke invite.')
        return
      }
      setPendingInvites((prev) => (prev ?? []).filter((i) => i.id !== inviteId))
    } catch {
      setActionError('Network error. Please try again.')
    } finally {
      setActionLoading(null)
    }
  }

  async function handleRemoveMember(memberId: string, memberEmail: string) {
    if (!confirm(`Remove ${memberEmail} from your team?`)) return
    setActionError(null)
    setActionLoading({ type: 'remove', id: memberId })
    try {
      const res = await fetch('/api/team/remove-member', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ memberId }),
      })
      const data = await res.json()
      if (!res.ok) {
        setActionError((data as { error?: string }).error ?? 'Failed to remove member.')
        return
      }
      setMembers((prev) => (prev ?? []).filter((m) => m.id !== memberId))
    } catch {
      setActionError('Network error. Please try again.')
    } finally {
      setActionLoading(null)
    }
  }

  useEffect(() => {
    if (tier !== 'gigachad') return

    async function loadCompetitors() {
      try {
        const res = await fetch('/api/competitors')
        const data = await res.json()
        if (!res.ok) {
          setCompetitors([])
          return
        }
        setCompetitors(
          (data as { competitors: { id: string; name: string | null; rating: number | null; reviewCount: number | null }[] }).competitors
        )
      } catch {
        setCompetitors([])
      }
    }

    void loadCompetitors()
  }, [tier])

  async function handleSearchCompetitors() {
    setCompetitorSearchError(null)
    setSearching(true)
    try {
      const res = await fetch('/api/competitors/search', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: searchQuery.trim() }),
      })
      const data = await res.json()
      if (!res.ok) {
        const err = (data as { error?: string }).error
        if (err === 'invalid_query') {
          setCompetitorSearchError('Enter something to search.')
        } else if (err === 'no_location') {
          setCompetitorSearchError('Connect your Google Business Profile first to search nearby.')
        } else if (err === 'places_unavailable') {
          setCompetitorSearchError('Search is temporarily unavailable. Try again.')
        } else {
          setCompetitorSearchError("Couldn't search. Try again.")
        }
        setSearchResults(null)
        return
      }
      setSearchResults((data as { results: { placeId: string; name: string; address: string }[] }).results)
    } catch {
      setCompetitorSearchError("Couldn't search. Try again.")
    } finally {
      setSearching(false)
    }
  }

  async function handleAddCompetitor(result: { placeId: string; name: string; address: string }) {
    setCompetitorActionError(null)
    setAdding(result.placeId)
    try {
      const res = await fetch('/api/competitors', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ placeId: result.placeId }),
      })
      const data = await res.json()
      if (!res.ok) {
        const err = (data as { error?: string }).error
        if (err === 'already_added') {
          setCompetitorActionError('Already added.')
        } else if (err === 'limit_reached') {
          setCompetitorActionError("You've reached the 5-competitor limit.")
        } else {
          setCompetitorActionError('Failed to add competitor.')
        }
        return
      }
      const { id } = data as { id: string }
      setCompetitors((prev) => [...(prev ?? []), { id, name: result.name, rating: null, reviewCount: null }])
      setSearchResults((prev) => (prev ?? []).filter((r) => r.placeId !== result.placeId))
    } catch {
      setCompetitorActionError('Network error. Please try again.')
    } finally {
      setAdding(null)
    }
  }

  async function handleRemoveCompetitor(id: string) {
    setCompetitorActionError(null)
    setRemovingCompetitorId(id)
    try {
      const res = await fetch(`/api/competitors/${id}`, { method: 'DELETE' })
      const data = await res.json()
      if (!res.ok) {
        setCompetitorActionError((data as { error?: string }).error ?? 'Failed to remove competitor.')
        return
      }
      setCompetitors((prev) => (prev ?? []).filter((c) => c.id !== id))
    } catch {
      setCompetitorActionError('Network error. Please try again.')
    } finally {
      setRemovingCompetitorId(null)
    }
  }

  const handleUpgrade = async (tier: 'chad' | 'gigachad') => {
    setLoadingTier(tier)
    try {
      const res = await fetch('/api/create-checkout-session', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ tier, billingInterval })
      })
      if (!res.ok) {
        const errText = await res.text()
        console.error('Checkout session creation failed:', res.status, errText)
        alert('Could not start checkout. Please try again.')
        setLoadingTier(null)
        return
      }
      const data = await res.json()
      if (data?.url) {
        window.location.href = data.url
      } else {
        console.error('Checkout response missing url:', data)
        alert('Could not start checkout. Please try again.')
        setLoadingTier(null)
      }
    } catch (err) {
      console.error('Checkout error:', err)
      alert('Could not start checkout. Please try again.')
      setLoadingTier(null)
    }
  }

  async function handleManageBilling() {
    setBillingError(null)
    setManagingBilling(true)
    try {
      const res = await fetch('/api/create-portal-session', { method: 'POST' })
      const data = await res.json()
      if (!res.ok || !data.url) {
        setBillingError(data.message || 'Something went wrong. Please try again.')
        setManagingBilling(false)
        return
      }
      window.location.href = data.url
    } catch {
      setBillingError('Something went wrong. Please try again.')
      setManagingBilling(false)
    }
  }

  async function saveBizInfo() {
    if (!businessName.trim()) return
    setBizStatus('saving')
    setBizError('')
    const { error } = await supabase
      .from('businesses')
      .update({ name: businessName.trim(), business_type: businessType })
      .eq('id', businessId)
    if (error) {
      setBizStatus('error')
      setBizError(error.message)
      setTimeout(() => setBizStatus('idle'), 3000)
    } else {
      // Also keep users.business_name in sync for backwards compat (deprecated)
      await supabase
        .from('users')
        .update({ business_name: businessName.trim(), business_type: businessType })
        .eq('id', userId)
      setBizStatus('saved')
      setTimeout(() => setBizStatus('idle'), 3000)
    }
  }

  async function savePassword() {
    if (newPassword.length < 12) {
      setPwError('Password must be at least 12 characters')
      return
    }
    if (newPassword !== confirmPassword) {
      setPwError('Passwords do not match')
      return
    }
    setPwStatus('saving')
    setPwError('')
    const { error } = await supabase.auth.updateUser({ password: newPassword })
    if (error) {
      setPwStatus('error')
      setPwError(error.message)
      setTimeout(() => { setPwStatus('idle'); setPwError('') }, 3000)
    } else {
      setPwStatus('saved')
      setNewPassword('')
      setConfirmPassword('')
      setTimeout(() => setPwStatus('idle'), 3000)
    }
  }

  async function saveDigestPreference(pref: string, time: string, day: string) {
    setDigestStatus('saving')
    try {
      const res = await fetch('/api/settings/digest-preference', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ preference: pref, time, day }),
      })
      if (!res.ok) {
        setDigestStatus('error')
        setTimeout(() => setDigestStatus('idle'), 2000)
      } else {
        setDigestStatus('saved')
        setTimeout(() => setDigestStatus('idle'), 2000)
      }
    } catch {
      setDigestStatus('error')
      setTimeout(() => setDigestStatus('idle'), 2000)
    }
  }

  async function handleToggle() {
    const newValue = !emailAlerts
    setEmailAlerts(newValue)
    setToggleStatus('saving')
    const { error } = await supabase
      .from('users')
      .update({ email_alerts_enabled: newValue })
      .eq('id', userId)
    if (error) {
      setEmailAlerts(!newValue)
      setToggleStatus('error')
      setTimeout(() => setToggleStatus('idle'), 2000)
    } else {
      setToggleStatus('saved')
      setTimeout(() => setToggleStatus('idle'), 2000)
    }
  }

  async function saveAlertPreference(allReviews: boolean) {
    setAlertAllReviews(allReviews)
    setAlertPrefStatus('saving')
    const { error } = await supabase
      .from('users')
      .update({ email_alert_filter: allReviews ? 'all' : 'bad_only' })
      .eq('id', userId)
    if (error) {
      setAlertAllReviews(!allReviews)
      setAlertPrefStatus('error')
      setTimeout(() => setAlertPrefStatus('idle'), 2000)
    } else {
      setAlertPrefStatus('saved')
      setTimeout(() => setAlertPrefStatus('idle'), 2000)
    }
  }

  async function handleDownloadQR() {
    setQrLoading(true)
    const res = await fetch('/api/qr')
    if (!res.ok) {
      alert('Failed to generate QR code')
      setQrLoading(false)
      return
    }
    const blob = await res.blob()
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'ominvo-qr.png'
    a.click()
    URL.revokeObjectURL(url)
    setQrLoading(false)
  }

  async function handleMonthlyReportToggle() {
    const newValue = !monthlyReport
    setMonthlyReport(newValue)
    setMonthlyReportStatus('saving')
    try {
      const res = await fetch('/api/settings/monthly-report', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ enabled: newValue }),
      })
      if (!res.ok) {
        setMonthlyReport(!newValue)
        setMonthlyReportStatus('error')
        setTimeout(() => setMonthlyReportStatus('idle'), 2000)
      } else {
        setMonthlyReportStatus('saved')
        setTimeout(() => setMonthlyReportStatus('idle'), 2000)
      }
    } catch {
      setMonthlyReport(!newValue)
      setMonthlyReportStatus('error')
      setTimeout(() => setMonthlyReportStatus('idle'), 2000)
    }
  }

  async function handleGbpDisconnect() {
    if (disconnecting) return
    setDisconnecting(true)
    setDisconnectError(null)
    try {
      const res = await fetch('/api/gbp/disconnect', { method: 'POST' })
      if (res.ok) {
        router.refresh()
      } else {
        const j = await res.json().catch(() => ({}))
        setDisconnectError(
          j.error === 'forbidden'
            ? 'Only the business owner can disconnect.'
            : "Couldn't disconnect — please try again."
        )
        setDisconnecting(false)
      }
    } catch {
      setDisconnectError('Network error — please try again.')
      setDisconnecting(false)
    }
  }

  async function handleGbpRetry() {
    if (retrying) return
    setRetrying(true); setRetryError(null)
    try {
      const res = await fetch('/api/gbp/location-meta', { method: 'POST' })
      const j = await res.json().catch(() => ({}))
      if (res.ok && j.ok) { router.refresh() }
      else {
        setRetryError(j.reason === 'no_location_found'
          ? 'No Business Profile listing was found on that Google account.'
          : "Couldn't finish connecting — please try again.")
        setRetrying(false)
      }
    } catch { setRetryError('Network error — please try again.'); setRetrying(false) }
  }

  return (
    <div className="space-y-6">
      {!isOwner && (
        <div className="bg-[#F5B84B]/10 border border-[#F5B84B]/30 rounded-2xl p-4 mb-6">
          <p className="text-sm text-[#F5B84B] font-medium">Team member view</p>
          <p className="text-sm text-gray-300 mt-1">
            You&apos;re a team member on this business. Notifications and your account are yours to manage.{' '}
            Business info, billing, and team management can only be changed by the business owner.
          </p>
        </div>
      )}
      {/* ── Card 1: Business Info ──────────────────────────────── */}
      <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
        <h2 className="font-serif text-xl font-semibold text-white mb-6">Business Info</h2>
        <div className="space-y-4">
          <div>
            <label className="block text-sm text-gray-400 mb-1.5">Business name</label>
            <input
              type="text"
              required
              readOnly={!isOwner}
              value={businessName}
              onChange={(e) => setBusinessName(e.target.value)}
              className={`w-full bg-white/5 border border-white/10 rounded-xl px-4 py-2.5 text-sm focus:outline-none transition-colors ${!isOwner ? 'text-gray-500 cursor-default' : 'text-white focus:border-white/30'}`}
            />
          </div>
          <div>
            <label className="block text-sm text-gray-400 mb-1.5">Business type</label>
            <select
              value={businessType}
              onChange={(e) => setBusinessType(e.target.value as BusinessType)}
              disabled={!isOwner}
              className={`w-full bg-[#111111] border border-white/10 rounded-xl px-4 py-2.5 text-sm focus:outline-none transition-colors appearance-none ${!isOwner ? 'text-gray-500 cursor-default opacity-60' : 'text-white focus:border-white/30'}`}
            >
              {BUSINESS_TYPES.map(({ label, value }) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </select>
          </div>
          <div className="flex items-center gap-3 pt-1">
            {isOwner ? (
              <>
                <button
                  onClick={saveBizInfo}
                  disabled={bizStatus === 'saving'}
                  className="inline-flex items-center gap-2 bg-white text-black rounded-full px-5 py-2 text-sm font-medium hover:bg-gray-100 transition-colors disabled:opacity-60 disabled:cursor-not-allowed"
                >
                  {bizStatus === 'saving' ? (
                    <>
                      <Loader2 size={14} className="animate-spin" />
                      Saving...
                    </>
                  ) : (
                    'Save changes'
                  )}
                </button>
                {bizStatus === 'saved' && (
                  <span className="text-green-400 text-sm">Saved</span>
                )}
                {bizStatus === 'error' && (
                  <span className="text-red-400 text-sm">{bizError || 'Failed to save'}</span>
                )}
              </>
            ) : (
              <p className="text-gray-500 text-sm">Only the business owner can edit this.</p>
            )}
          </div>
        </div>
      </div>

      {/* ── Card: Google Business Profile ──────────────────────── */}
      <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
        <h2 className="font-serif text-xl font-semibold text-white mb-6">Google Business Profile</h2>
        {gbpConnectedAt ? (
          <>
            <p className="text-white font-semibold text-sm">Google Business Profile connected</p>
            <p className="text-gray-400 text-sm mt-1">{gbpLocationName ?? 'Location not yet identified'}</p>
            <p className="text-gray-500 text-xs mt-1">
              Connected {new Date(gbpConnectedAt).toLocaleDateString()}
            </p>
            {!confirmingDisconnect ? (
              <button
                onClick={() => setConfirmingDisconnect(true)}
                className="mt-4 px-4 py-2 text-sm rounded-full border border-white/20 text-white hover:bg-white/5 transition-colors"
              >
                Disconnect
              </button>
            ) : (
              <div className="border border-white/10 rounded-xl p-4 mt-4">
                <p className="text-white font-semibold text-sm">Disconnect Google Business Profile?</p>
                <p className="text-gray-400 text-sm mt-1">
                  Ominvo will stop syncing new reviews and can no longer post replies on your behalf. Your existing reviews stay in your dashboard. You&apos;ll need to reconnect to resume.
                </p>
                {disconnectError && (
                  <p className="text-red-400 text-sm mt-2">{disconnectError}</p>
                )}
                <div className="flex items-center gap-3 mt-4">
                  <button
                    onClick={handleGbpDisconnect}
                    disabled={disconnecting}
                    className="px-4 py-2 text-sm rounded-full bg-red-500/90 text-white hover:bg-red-500 transition-colors disabled:opacity-50"
                  >
                    {disconnecting ? 'Disconnecting…' : 'Yes, disconnect'}
                  </button>
                  <button
                    onClick={() => { setConfirmingDisconnect(false); setDisconnectError(null) }}
                    className="px-4 py-2 text-sm rounded-full border border-white/20 text-white hover:bg-white/5 transition-colors"
                  >
                    Cancel
                  </button>
                </div>
              </div>
            )}
          </>
        ) : (
          <>
            <p className="text-white font-semibold text-sm">Google Business Profile not connected</p>
            <p className="text-gray-400 text-sm mt-1">Connect to start syncing your reviews and posting replies.</p>
            <a
              href="/api/gbp/connect"
              className="mt-4 inline-flex items-center justify-center px-5 py-2.5 bg-white text-black text-sm font-medium rounded-full hover:bg-gray-100 transition-colors"
            >
              Connect Google Business Profile
            </a>
            {gbpHasToken && (
              <div className="mt-3">
                <p className="text-amber-400 text-xs mb-2">A connection was started but didn&apos;t finish. You can retry without reconnecting.</p>
                <button onClick={handleGbpRetry} disabled={retrying}
                  className="px-4 py-2 text-sm rounded-full border border-white/20 text-white hover:bg-white/5 transition-colors disabled:opacity-50">
                  {retrying ? 'Retrying…' : 'Retry connection'}
                </button>
                {retryError && <p className="text-red-400 text-sm mt-2">{retryError}</p>}
              </div>
            )}
          </>
        )}
      </div>

      {/* ── Card 2: Account ────────────────────────────────────── */}
      <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
        <h2 className="font-serif text-xl font-semibold text-white mb-6">Account</h2>
        <div className="space-y-4">
          <div>
            <label className="block text-sm text-gray-400 mb-1.5">Email</label>
            <p className="text-gray-400 text-sm py-1">{email}</p>
            <p className="text-gray-500 text-xs mt-1">Contact support to change your email</p>
          </div>

          {hasPassword ? (
            <div className="space-y-4 border-t border-white/[0.08] pt-4">
              <div>
                <label className="block text-sm text-gray-400 mb-1.5">New password</label>
                <div className="relative">
                  <input
                    type={showNewPassword ? 'text' : 'password'}
                    value={newPassword}
                    onChange={(e) => {
                      setNewPassword(e.target.value)
                      setPwError('')
                    }}
                    className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-2.5 pr-10 text-white text-sm focus:outline-none focus:border-white/30 transition-colors"
                  />
                  <button
                    type="button"
                    onClick={() => setShowNewPassword(v => !v)}
                    className="absolute inset-y-0 right-3 flex items-center text-gray-500 hover:text-gray-300 transition-colors"
                    aria-label={showNewPassword ? 'Hide password' : 'Show password'}
                  >
                    {showNewPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                  </button>
                </div>
              </div>
              <div>
                <label className="block text-sm text-gray-400 mb-1.5">Confirm password</label>
                <div className="relative">
                  <input
                    type={showConfirmPassword ? 'text' : 'password'}
                    value={confirmPassword}
                    onChange={(e) => {
                      setConfirmPassword(e.target.value)
                      setPwError('')
                    }}
                    className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-2.5 pr-10 text-white text-sm focus:outline-none focus:border-white/30 transition-colors"
                  />
                  <button
                    type="button"
                    onClick={() => setShowConfirmPassword(v => !v)}
                    className="absolute inset-y-0 right-3 flex items-center text-gray-500 hover:text-gray-300 transition-colors"
                    aria-label={showConfirmPassword ? 'Hide password' : 'Show password'}
                  >
                    {showConfirmPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                  </button>
                </div>
              </div>
              {pwError && <p className="text-red-400 text-sm">{pwError}</p>}
              <div className="flex items-center gap-3">
                <button
                  onClick={savePassword}
                  disabled={pwStatus === 'saving'}
                  className="inline-flex items-center gap-2 bg-white text-black rounded-full px-5 py-2 text-sm font-medium hover:bg-gray-100 transition-colors disabled:opacity-60 disabled:cursor-not-allowed"
                >
                  {pwStatus === 'saving' ? (
                    <>
                      <Loader2 size={14} className="animate-spin" />
                      Saving...
                    </>
                  ) : (
                    'Update password'
                  )}
                </button>
                {pwStatus === 'saved' && (
                  <span className="text-green-400 text-sm">Password updated</span>
                )}
              </div>
            </div>
          ) : (
            <div className="border-t border-white/[0.08] pt-4 space-y-4">
              <div>
                <p className="text-white text-sm font-medium mb-1">Set a backup password</p>
                <p className="text-gray-500 text-sm">
                  You signed in with Google. Add a password so you can also sign in with email.
                </p>
              </div>
              <div>
                <label className="block text-sm text-gray-400 mb-1.5">New password</label>
                <div className="relative">
                  <input
                    type={showNewPassword ? 'text' : 'password'}
                    value={newPassword}
                    onChange={(e) => { setNewPassword(e.target.value); setPwError('') }}
                    className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-2.5 pr-10 text-white text-sm focus:outline-none focus:border-white/30 transition-colors"
                    placeholder="Min. 12 characters"
                  />
                  <button
                    type="button"
                    onClick={() => setShowNewPassword(v => !v)}
                    className="absolute inset-y-0 right-3 flex items-center text-gray-500 hover:text-gray-300 transition-colors"
                    aria-label={showNewPassword ? 'Hide password' : 'Show password'}
                  >
                    {showNewPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                  </button>
                </div>
              </div>
              <div>
                <label className="block text-sm text-gray-400 mb-1.5">Confirm password</label>
                <div className="relative">
                  <input
                    type={showConfirmPassword ? 'text' : 'password'}
                    value={confirmPassword}
                    onChange={(e) => { setConfirmPassword(e.target.value); setPwError('') }}
                    className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-2.5 pr-10 text-white text-sm focus:outline-none focus:border-white/30 transition-colors"
                    placeholder="Repeat password"
                  />
                  <button
                    type="button"
                    onClick={() => setShowConfirmPassword(v => !v)}
                    className="absolute inset-y-0 right-3 flex items-center text-gray-500 hover:text-gray-300 transition-colors"
                    aria-label={showConfirmPassword ? 'Hide password' : 'Show password'}
                  >
                    {showConfirmPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                  </button>
                </div>
              </div>
              {pwError && <p className="text-red-400 text-sm">{pwError}</p>}
              <div className="flex items-center gap-3">
                <button
                  onClick={savePassword}
                  disabled={pwStatus === 'saving'}
                  className="inline-flex items-center gap-2 bg-white text-black rounded-full px-5 py-2 text-sm font-medium hover:bg-gray-100 transition-colors disabled:opacity-60 disabled:cursor-not-allowed"
                >
                  {pwStatus === 'saving' ? (
                    <>
                      <Loader2 size={14} className="animate-spin" />
                      Saving...
                    </>
                  ) : (
                    'Set password'
                  )}
                </button>
                {pwStatus === 'saved' && (
                  <span className="text-green-400 text-sm">Password set</span>
                )}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Card 3: Notifications */}
      {tier === 'noob' ? (
        <div className="bg-white/5 border border-white/10 rounded-2xl p-6 relative overflow-hidden">
          {/* Blurred ghost */}
          <div className="opacity-30 select-none pointer-events-none blur-sm">
            <h2 className="font-serif text-xl font-semibold text-white mb-6">Notifications</h2>
            <div className="flex items-start justify-between gap-4">
              <div>
                <p className="text-white text-sm font-medium mb-1">Email alerts for new reviews</p>
                <p className="text-gray-500 text-sm">Get notified at your account email when a new review arrives.</p>
              </div>
              <div className="relative inline-flex h-6 w-11 items-center rounded-full bg-[#F5B84B]">
                <span className="inline-block h-4 w-4 rounded-full bg-white shadow translate-x-6" />
              </div>
            </div>
          </div>
          {/* Lock overlay */}
          <div className="absolute inset-0 flex flex-col items-center justify-center gap-3 rounded-2xl" style={{ background: 'rgba(10,10,10,0.60)', backdropFilter: 'blur(4px)' }}>
            <div className="w-10 h-10 rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/20 flex items-center justify-center">
              <Lock size={16} className="text-[#F5B84B]" />
            </div>
            <p className="text-white text-sm font-semibold">Email alerts — Chad &amp; above</p>
            <p className="text-gray-400 text-xs text-center max-w-[220px]">Get notified the moment a new review arrives. Upgrade to Chad to unlock.</p>
            <button
              onClick={() => handleUpgrade('chad')}
              disabled={loadingTier !== null}
              className={`mt-1 rounded-full px-5 py-2 text-sm font-semibold transition hover:opacity-90 ${loadingTier !== null ? 'opacity-60 cursor-not-allowed' : ''}`}
              style={{ backgroundColor: '#F5B84B', color: '#000' }}
            >
              {loadingTier === 'chad' ? (
                <span className="inline-flex items-center gap-2">
                  <Loader2 size={14} className="animate-spin" />
                  Loading...
                </span>
              ) : 'Upgrade to Chad'}
            </button>
          </div>
        </div>
      ) : (
        <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
          <h2 className="font-serif text-xl font-semibold text-white mb-6">Notifications</h2>
          <div className="space-y-6">

            {/* On/off toggle */}
            <div className="flex items-start justify-between gap-4">
              <div>
                <p className="text-white text-sm font-medium mb-1">Email alerts for new reviews</p>
                <p className="text-gray-500 text-sm">
                  Get notified at your account email when a new review arrives.
                </p>
              </div>
              <div className="flex items-center gap-2 flex-shrink-0 pt-0.5">
                <button
                  type="button"
                  role="switch"
                  aria-checked={emailAlerts}
                  onClick={handleToggle}
                  disabled={toggleStatus === 'saving'}
                  className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors focus:outline-none disabled:opacity-60 ${
                    emailAlerts ? 'bg-[#F5B84B]' : 'bg-white/20'
                  }`}
                >
                  <span
                    className={`inline-block h-4 w-4 rounded-full bg-white shadow transition-transform ${
                      emailAlerts ? 'translate-x-6' : 'translate-x-1'
                    }`}
                  />
                </button>
                {toggleStatus === 'saving' && <span className="text-gray-400 text-xs">Saving...</span>}
                {toggleStatus === 'saved' && <span className="text-green-400 text-xs">Saved</span>}
                {toggleStatus === 'error' && <span className="text-red-400 text-xs">Failed</span>}
              </div>
            </div>

            {/* Alert preference — only shown when alerts are on */}
            {emailAlerts && (
              <div className="border-t border-white/[0.08] pt-5">
                <p className="text-white text-sm font-medium mb-1">Which reviews trigger an alert?</p>
                <p className="text-gray-500 text-sm mb-4">
                  Choose whether you want to be notified for every new review, or only when a bad review (1–3 stars) comes in.
                </p>
                <div className="flex items-center gap-3">
                  <div className="flex items-center rounded-full border border-white/10 bg-white/5 p-0.5">
                    <button
                      onClick={() => saveAlertPreference(true)}
                      className={`rounded-full px-4 py-1.5 text-sm font-medium transition-all ${
                        alertAllReviews
                          ? 'bg-[#F5B84B] text-black'
                          : 'text-gray-500 hover:text-gray-300'
                      }`}
                    >
                      All reviews
                    </button>
                    <button
                      onClick={() => saveAlertPreference(false)}
                      className={`rounded-full px-4 py-1.5 text-sm font-medium transition-all ${
                        !alertAllReviews
                          ? 'bg-[#F5B84B] text-black'
                          : 'text-gray-500 hover:text-gray-300'
                      }`}
                    >
                      1–3 ★ only
                    </button>
                  </div>
                  {alertPrefStatus === 'saving' && <span className="text-gray-400 text-xs">Saving...</span>}
                  {alertPrefStatus === 'saved' && <span className="text-green-400 text-xs">Saved</span>}
                  {alertPrefStatus === 'error' && <span className="text-red-400 text-xs">Failed</span>}
                </div>
                <p className="text-gray-600 text-xs mt-3">
                  {alertAllReviews
                    ? 'You will receive an email for every new review.'
                    : 'You will only receive an email when a 1–3 star review arrives.'}
                </p>
              </div>
            )}

            {/* Digest emails — coming soon */}
            {(tier === 'chad' || tier === 'gigachad') && (
              <div className="border-t border-white/[0.08] pt-5">
                <div className="relative overflow-hidden rounded-xl">
                  {/* Blurred ghost */}
                  <div className="opacity-50 select-none pointer-events-none blur-sm p-1">
                    <p className="text-white text-sm font-medium mb-3">How often do you want to be notified?</p>
                    <div className="flex items-center rounded-full border border-white/10 bg-white/5 p-0.5 w-fit mb-3">
                      {(['Instant', 'Daily', 'Weekly'] as const).map((opt) => (
                        <span
                          key={opt}
                          className={`rounded-full px-4 py-1.5 text-sm font-medium ${opt === 'Instant' ? 'bg-[#F5B84B] text-black' : 'text-gray-500'}`}
                        >
                          {opt}
                        </span>
                      ))}
                    </div>
                    <select disabled className="bg-[#111111] border border-white/10 rounded-xl px-4 py-2 text-white text-sm appearance-none">
                      <option>8:00 AM</option>
                    </select>
                  </div>
                  {/* Coming soon overlay */}
                  <div className="absolute inset-0 flex flex-col items-center justify-center gap-2 rounded-xl" style={{ background: 'rgba(10,10,10,0.65)', backdropFilter: 'blur(4px)' }}>
                    <span className="text-xs font-medium text-amber-400 bg-amber-400/10 px-2 py-0.5 rounded-full">Coming Soon</span>
                    <p className="text-gray-400 text-xs text-center max-w-[240px]">Digest emails launch when we hit our first 10 customers.</p>
                  </div>
                </div>
              </div>
            )}

          </div>
        </div>
      )}

      {/* ── Card 4: Your Plan ──────────────────────────────────── */}
      <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
        <h2 className="font-serif text-xl font-semibold text-white mb-6">Your Plan</h2>
        <span
          className="inline-flex items-center rounded-full px-3 py-1 text-sm font-semibold border"
          style={{
            color: '#F5B84B',
            borderColor: 'rgba(245,184,75,0.3)',
            backgroundColor: 'rgba(245,184,75,0.1)',
          }}
        >
          {TIER_LABELS[tier]}
        </span>
        <p className="text-gray-400 text-sm mt-4">{TIER_BENEFITS[tier]}</p>
        {showUpgradedBanner && (
          <div className="mt-4 rounded-xl border border-yellow-400/30 bg-yellow-400/10 px-4 py-3 text-sm font-medium text-yellow-400">
            Welcome to Chad! Your account has been upgraded.
          </div>
        )}

        {(tier === 'chad' || tier === 'gigachad') && isOwner && (
          <button
            onClick={handleManageBilling}
            disabled={managingBilling}
            className="mt-4 rounded-full border border-white/20 px-6 py-2 text-sm font-medium text-white transition hover:bg-white/5 disabled:opacity-50"
          >
            {managingBilling ? 'Redirecting...' : 'Manage billing'}
          </button>
        )}
        {billingError && (
          <div className="mt-3">
            <ServiceOutageBanner message={billingError} onDismiss={() => setBillingError(null)} />
          </div>
        )}
        {!isOwner && (
          <p className="text-gray-500 text-sm mt-4">Billing is managed by the business owner.</p>
        )}

        {tier === 'gigachad' ? (
          <p className="text-gray-400 text-sm mt-6">You&apos;re on the top plan.</p>
        ) : tier === 'lifetime' ? (
          <div className="mt-6 bg-white/[0.03] border border-white/[0.08] rounded-2xl p-6">
            <div>
              <span
                className="inline-flex items-center rounded-full px-3 py-1 text-sm font-semibold border"
                style={{ color: '#F5B84B', borderColor: 'rgba(245,184,75,0.3)', backgroundColor: 'rgba(245,184,75,0.1)' }}
              >
                Lifetime Deal
              </span>
              <p className="font-serif text-xl font-semibold text-white mt-4 mb-2">
                Lifetime Deal — you&apos;re all set.
              </p>
              <p className="text-gray-300 text-sm leading-relaxed mb-2">
                50 AI replies/month · 1 location · Google only · no subscription
              </p>
              <p className="text-gray-500 text-xs leading-relaxed">
                Want more? Upgrading to Chad starts a new monthly or annual
                subscription — your lifetime access ends when you upgrade.
              </p>
            </div>
            {isOwner && (
              <div className="mt-6">
                <button
                  onClick={() => setShowUpgradeFromLifetime(true)}
                  disabled={loadingTier !== null}
                  className={`block w-full text-center bg-[#F5B84B] text-black rounded-full py-3 text-sm font-bold transition-colors ${loadingTier !== null ? 'opacity-70 cursor-not-allowed' : 'hover:bg-[#e5a93b]'}`}
                >
                  Upgrade to Chad
                </button>
              </div>
            )}
          </div>
        ) : (
          <div className="mt-6">
            {/* Billing interval toggle */}
            <div className="flex justify-start mb-5">
              <GlobeToggle value={billingInterval} onChange={setBillingInterval} />
            </div>

            {/* Upgrade cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {/* Chad card — noob only */}
              {tier === 'noob' && (
                <div className="bg-[#1a1508] border-2 border-[#F5B84B]/45 rounded-3xl p-7 flex flex-col">
                  <p className="text-white font-semibold text-xl mb-1.5">Chad</p>
                  <div className="mb-4">
                    {billingInterval === 'annual' ? (
                      <>
                        <span className="font-serif text-4xl text-[#F5B84B]">$24</span>
                        <span className="text-gray-500 text-sm ml-1.5">/mo</span>
                        <p className="text-[#F5B84B]/70 text-xs mt-1.5">billed annually ($288/yr)</p>
                      </>
                    ) : (
                      <>
                        <span className="font-serif text-4xl text-[#F5B84B]">$30</span>
                        <span className="text-gray-500 text-sm ml-1.5">/mo</span>
                        <p className="text-gray-500 text-xs mt-1.5">billed monthly</p>
                      </>
                    )}
                  </div>
                  <p className="text-gray-300 text-sm leading-relaxed mb-5 flex-1">
                    Unlimited reviews, unlimited AI replies, email alerts.
                  </p>
                  {isOwner && (
                    <button
                      onClick={() => handleUpgrade('chad')}
                      disabled={loadingTier !== null}
                      className={`block w-full text-center bg-[#F5B84B] text-black rounded-full py-3 text-sm font-bold transition-colors ${loadingTier !== null ? 'opacity-70 cursor-not-allowed' : 'hover:bg-[#e5a93b]'}`}
                    >
                      {loadingTier === 'chad' ? (
                        <span className="inline-flex items-center justify-center gap-2">
                          <Loader2 size={14} className="animate-spin" />
                          Loading...
                        </span>
                      ) : 'Upgrade to Chad'}
                    </button>
                  )}
                </div>
              )}

              {/* GigaChad card — noob and chad */}
              <div className="bg-[#161616] border border-white/[0.12] rounded-3xl p-7 flex flex-col">
                <p className="text-white font-semibold text-xl mb-1.5">GigaChad</p>
                <div className="mb-4">
                  {billingInterval === 'annual' ? (
                    <>
                      <span className="font-serif text-4xl text-white">$79</span>
                      <span className="text-gray-500 text-sm ml-1.5">/mo</span>
                      <p className="text-[#F5B84B]/70 text-xs mt-1.5">billed annually ($948/yr)</p>
                    </>
                  ) : (
                    <>
                      <span className="font-serif text-4xl text-white">$99</span>
                      <span className="text-gray-500 text-sm ml-1.5">/mo</span>
                      <p className="text-gray-600 text-xs mt-1.5">billed monthly</p>
                    </>
                  )}
                </div>
                <p className="text-gray-300 text-sm leading-relaxed mb-5 flex-1">
                  Everything in Chad, plus QR codes, smart filters, competitor tracking.
                </p>
                {isOwner && (
                  <button
                    onClick={() => handleUpgrade('gigachad')}
                    disabled={loadingTier !== null}
                    className={`block w-full text-center border border-[#F5B84B]/40 text-[#F5B84B] rounded-full py-3 text-sm font-semibold transition-colors ${loadingTier !== null ? 'opacity-70 cursor-not-allowed' : 'hover:bg-[#F5B84B]/10'}`}
                  >
                    {loadingTier === 'gigachad' ? (
                      <span className="inline-flex items-center justify-center gap-2">
                        <Loader2 size={14} className="animate-spin" />
                        Loading...
                      </span>
                    ) : 'Upgrade to GigaChad'}
                  </button>
                )}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* ── Refer & Save ───────────────────────────────────────── */}
      <div className="rounded-2xl bg-white/[0.02] border border-white/[0.08] p-6">
        <h2 className="font-serif text-lg text-white mb-1">Refer & Save</h2>
        <p className="text-gray-400 text-sm mb-5">
          Send another business owner our way. If they sign up through your link, we cut your bill.
        </p>
        <ReferralShareCard
          code={referralCode}
          referrals={successfulReferrals}
          discount={discountPercentForReferrals(successfulReferrals)}
        />
        <p className="text-xs text-gray-500 mt-4">
          Discount ladder: 1 = 5%, 2 = 6%, 3 = 7%, 4 = 8%, 5 = 9%, 6 or more = 10% (cap). Applied to your monthly subscription. Manually credited during beta.
        </p>
      </div>

      {/* ── Card 5: GigaChad Features (noob only, owner only) ─── */}
      {tier === 'noob' && isOwner && (
        <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
          <h2 className="font-serif text-xl font-semibold text-white mb-2">GigaChad Features</h2>
          <p className="text-gray-500 text-sm mb-6">Unlock advanced tools for serious growth.</p>
          <div className="space-y-3 mb-6">
            <div className="flex items-center gap-3 p-4 bg-white/[0.03] border border-white/[0.06] rounded-xl">
              <div className="w-8 h-8 rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/20 flex items-center justify-center flex-shrink-0">
                <Lock size={14} className="text-[#F5B84B]" />
              </div>
              <div>
                <p className="text-white text-sm font-medium">Team Accounts</p>
                <p className="text-gray-500 text-xs">Invite team members to manage reviews together.</p>
              </div>
            </div>
            <div className="flex items-center gap-3 p-4 bg-white/[0.03] border border-white/[0.06] rounded-xl">
              <div className="w-8 h-8 rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/20 flex items-center justify-center flex-shrink-0">
                <Lock size={14} className="text-[#F5B84B]" />
              </div>
              <div>
                <p className="text-white text-sm font-medium">Review Generation</p>
                <p className="text-gray-500 text-xs">QR codes and direct links to collect more reviews.</p>
              </div>
            </div>
          </div>
          <button
            onClick={() => handleUpgrade('gigachad')}
            disabled={loadingTier !== null}
            className={`rounded-full px-6 py-2 text-sm font-semibold transition hover:opacity-90 ${loadingTier !== null ? 'opacity-60 cursor-not-allowed' : ''}`}
            style={{ backgroundColor: '#F5B84B', color: '#000' }}
          >
            {loadingTier === 'gigachad' ? (
              <span className="inline-flex items-center gap-2">
                <Loader2 size={14} className="animate-spin" />
                Loading...
              </span>
            ) : 'Upgrade to GigaChad'}
          </button>
        </div>
      )}

      {/* ── QR Code: GigaChad-only ────────────────────────────── */}
      {tier === 'gigachad' && (
        <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
          <h2 className="font-serif text-xl font-semibold text-white mb-6">QR Code</h2>
          <p className="text-gray-500 text-sm mb-6">Share this QR code at your business — customers scan it to go straight to your Google review form.</p>
          <button
            onClick={handleDownloadQR}
            disabled={qrLoading}
            className="inline-flex items-center gap-2 bg-white text-black rounded-full px-5 py-2 text-sm font-medium hover:bg-gray-100 transition-colors disabled:opacity-60 disabled:cursor-not-allowed"
          >
            {qrLoading ? 'Generating…' : 'Download QR Code'}
          </button>
          <p className="text-sm text-gray-500 mt-2">Links to: ominvo.com/r/{businessId}</p>
        </div>
      )}

      {/* ── Monthly Report Card ────────────────────────────────── */}
      {tier === 'gigachad' ? (
        <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
          <div className="flex items-start justify-between gap-4">
            <div className="flex-1 min-w-0">
              <h2 className="font-serif text-xl font-semibold text-white mb-2">Monthly Report Card</h2>
              <p className="text-gray-500 text-sm">
                Get a snapshot of last month&apos;s reviews, AI replies, and response rate delivered to your inbox on the 1st of each month.
              </p>
            </div>
            <div className="flex items-center gap-2 flex-shrink-0 pt-0.5">
              <button
                type="button"
                role="switch"
                aria-checked={monthlyReport}
                onClick={handleMonthlyReportToggle}
                disabled={monthlyReportStatus === 'saving'}
                className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors focus:outline-none disabled:opacity-60 ${
                  monthlyReport ? 'bg-[#F5B84B]' : 'bg-white/20'
                }`}
              >
                <span
                  className={`inline-block h-4 w-4 rounded-full bg-white shadow transition-transform ${
                    monthlyReport ? 'translate-x-6' : 'translate-x-1'
                  }`}
                />
              </button>
              {monthlyReportStatus === 'saving' && <span className="text-gray-400 text-xs">Saving...</span>}
              {monthlyReportStatus === 'saved' && <span className="text-green-400 text-xs">Saved</span>}
              {monthlyReportStatus === 'error' && <span className="text-red-400 text-xs">Failed</span>}
            </div>
          </div>
          <p className="text-gray-600 text-xs mt-4">Sent on the 1st of every month at 9am ET.</p>
        </div>
      ) : (
        <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
          <div className="flex items-start gap-4">
            <div className="w-8 h-8 rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/20 flex items-center justify-center flex-shrink-0 mt-0.5">
              <Lock size={14} className="text-[#F5B84B]" />
            </div>
            <div className="flex-1 min-w-0">
              <h2 className="font-serif text-xl font-semibold text-white mb-2">Monthly Report Card</h2>
              <p className="text-gray-500 text-sm mb-4">
                Get a snapshot of last month&apos;s reviews, AI replies, and response rate delivered to your inbox on the 1st of each month.
              </p>
              <button
                onClick={() => handleUpgrade('gigachad')}
                disabled={loadingTier !== null}
                className={`rounded-full px-5 py-2 text-sm font-semibold transition hover:opacity-90 ${loadingTier !== null ? 'opacity-60 cursor-not-allowed' : ''}`}
                style={{ backgroundColor: '#F5B84B', color: '#000' }}
              >
                {loadingTier === 'gigachad' ? (
                  <span className="inline-flex items-center gap-2">
                    <Loader2 size={14} className="animate-spin" />
                    Loading...
                  </span>
                ) : 'Upgrade to GigaChad'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ── Cards 5–6: GigaChad-only ───────────────────────────── */}
      {tier === 'gigachad' && (
        <>
          <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
            <h2 className="font-serif text-xl font-semibold text-white mb-6">Team</h2>

            {/* Members */}
            <div className="space-y-3 mb-6">
              {members === null ? (
                <>
                  {[0, 1].map((i) => (
                    <div key={i} className="h-[60px] bg-white/[0.03] border border-white/[0.06] rounded-xl animate-pulse" />
                  ))}
                </>
              ) : (
                members.map((member) => (
                  <div key={member.id} className="flex items-center justify-between p-4 bg-white/[0.03] border border-white/[0.06] rounded-xl">
                    <div className="min-w-0 mr-3">
                      <p className="text-white text-sm font-medium truncate">{member.email}</p>
                    </div>
                    {member.role === 'owner' ? (
                      <span className="shrink-0 inline-flex items-center rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/20 px-2.5 py-0.5 text-[11px] font-medium text-[#F5B84B]">Owner</span>
                    ) : isOwner ? (
                      <button
                        onClick={() => handleRemoveMember(member.id, member.email)}
                        disabled={actionLoading?.type === 'remove' && actionLoading.id === member.id}
                        className="shrink-0 rounded-full border border-white/20 px-3 py-1 text-xs text-gray-400 hover:text-red-400 hover:border-red-400/40 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                      >
                        {actionLoading?.type === 'remove' && actionLoading.id === member.id ? 'Removing…' : 'Remove'}
                      </button>
                    ) : null}
                  </div>
                ))
              )}
            </div>

            {/* Pending invites */}
            {isOwner && pendingInvites !== null && pendingInvites.length > 0 && (
              <div className="mb-6">
                <p className="text-gray-500 text-[11px] font-medium uppercase tracking-wider mb-3">Pending invites</p>
                <div className="space-y-2">
                  {pendingInvites.map((inv) => (
                    <div key={inv.id} className="flex items-center justify-between p-3 bg-white/[0.03] border border-white/[0.06] rounded-xl">
                      <div className="min-w-0 mr-3">
                        <p className="text-gray-300 text-sm truncate">{inv.email}</p>
                        <p className="text-gray-600 text-xs mt-0.5">
                          Expires {new Date(inv.expires_at).toLocaleDateString()}
                        </p>
                      </div>
                      <button
                        onClick={() => handleRevoke(inv.id)}
                        disabled={actionLoading?.type === 'revoke' && actionLoading.id === inv.id}
                        className="shrink-0 rounded-full border border-white/20 px-3 py-1 text-xs text-gray-400 hover:text-white hover:border-white/40 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                      >
                        {actionLoading?.type === 'revoke' && actionLoading.id === inv.id ? 'Revoking…' : 'Revoke'}
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Action error — only relevant for owner actions */}
            {isOwner && actionError && (
              <p className="text-red-400 text-sm mb-4">{actionError}</p>
            )}

            {/* Invite form — owner only */}
            {isOwner ? (
              <div>
                <p className="text-gray-500 text-[11px] font-medium uppercase tracking-wider mb-3">Invite a team member</p>
                <div className="flex gap-2">
                  <input
                    type="email"
                    value={inviteEmail}
                    onChange={(e) => { setInviteEmail(e.target.value); setInviteError(null) }}
                    placeholder="colleague@company.com"
                    className="flex-1 min-w-0 bg-white/5 border border-white/10 rounded-xl px-4 py-2.5 text-white text-sm focus:outline-none focus:border-white/30 transition-colors placeholder-gray-600"
                  />
                  <button
                    onClick={handleInvite}
                    disabled={inviteSubmitting || !inviteEmail.trim()}
                    className="shrink-0 inline-flex items-center gap-2 bg-white text-black rounded-full px-4 py-2 text-sm font-medium hover:bg-gray-100 transition-colors disabled:opacity-60 disabled:cursor-not-allowed"
                  >
                    {inviteSubmitting ? 'Sending…' : 'Send invite'}
                  </button>
                </div>
                {inviteError && (
                  <p className="text-red-400 text-sm mt-2">{inviteError}</p>
                )}
              </div>
            ) : (
              <p className="text-gray-500 text-sm">Only the owner can invite or remove teammates.</p>
            )}
          </div>

          <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
            <h2 className="font-serif text-xl font-semibold text-white mb-2">Review Generation</h2>
            <p className="text-gray-500 text-sm mb-6">Share a direct link or QR code to make it easy for customers to leave reviews.</p>
            <div className="space-y-4">
              <div className="flex items-center justify-center h-32 bg-white/[0.03] border border-white/[0.06] rounded-xl">
                <p className="text-gray-600 text-xs">QR code is available on GigaChad</p>
              </div>
              <div>
                <label className="block text-sm text-gray-400 mb-1.5">Your review link</label>
                <input
                  type="text"
                  readOnly
                  placeholder="Available on GigaChad"
                  className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-2.5 text-gray-500 text-sm focus:outline-none cursor-not-allowed"
                />
              </div>
            </div>
          </div>

          <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
            <h2 className="font-serif text-xl font-semibold text-white mb-2">Competitors</h2>
            <p className="text-gray-500 text-sm mb-6">Track up to 5 nearby businesses. See how you compare on your dashboard.</p>

            <div className="space-y-3 mb-6">
              {competitors === null ? (
                <>
                  {[0, 1].map((i) => (
                    <div key={i} className="h-[48px] bg-white/[0.03] border border-white/[0.06] rounded-xl animate-pulse" />
                  ))}
                </>
              ) : competitors.length === 0 ? (
                <p className="text-gray-500 text-sm">None added yet.</p>
              ) : (
                competitors.map((c) => (
                  <div key={c.id} className="flex items-center justify-between p-4 bg-white/[0.03] border border-white/[0.06] rounded-xl">
                    <p className="text-white text-sm font-medium truncate">{c.name ?? 'Unknown place'}</p>
                    <button
                      onClick={() => handleRemoveCompetitor(c.id)}
                      disabled={removingCompetitorId === c.id}
                      className="shrink-0 text-gray-400 hover:text-red-400 text-xs transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      {removingCompetitorId === c.id ? 'Removing…' : 'Remove'}
                    </button>
                  </div>
                ))
              )}
            </div>

            {competitorActionError && (
              <p className="text-red-400 text-sm mb-4">{competitorActionError}</p>
            )}

            {competitors !== null && competitors.length >= 5 ? (
              <p className="text-gray-500 text-xs">Maximum of 5 competitors reached. Remove one to add another.</p>
            ) : (
              <div>
                <p className="text-gray-500 text-[11px] font-medium uppercase tracking-wider mb-3">Add a competitor</p>
                <div className="flex gap-2">
                  <input
                    type="text"
                    value={searchQuery}
                    onChange={(e) => { setSearchQuery(e.target.value); setCompetitorSearchError(null) }}
                    placeholder="Search nearby businesses…"
                    className="flex-1 min-w-0 bg-white/5 border border-white/10 rounded-xl px-4 py-2.5 text-white text-sm focus:outline-none focus:border-white/30 transition-colors placeholder-gray-600"
                  />
                  <button
                    onClick={handleSearchCompetitors}
                    disabled={searching || !searchQuery.trim()}
                    className="shrink-0 inline-flex items-center gap-2 bg-white text-black rounded-full px-4 py-2 text-sm font-medium hover:bg-gray-100 transition-colors disabled:opacity-60 disabled:cursor-not-allowed"
                  >
                    {searching ? 'Searching…' : 'Search'}
                  </button>
                </div>
                {competitorSearchError && (
                  <p className="text-red-400 text-sm mt-2">{competitorSearchError}</p>
                )}

                {searchResults && (
                  <div className="space-y-2 mt-4">
                    {searchResults.length === 0 ? (
                      <p className="text-gray-500 text-sm">No results.</p>
                    ) : (
                      searchResults.map((result) => (
                        <div key={result.placeId} className="flex items-center justify-between p-4 bg-white/[0.03] border border-white/[0.06] rounded-xl">
                          <div className="min-w-0 mr-3">
                            <p className="text-white text-sm truncate">{result.name}</p>
                            <p className="text-gray-500 text-xs truncate">{result.address}</p>
                          </div>
                          <button
                            onClick={() => handleAddCompetitor(result)}
                            disabled={adding === result.placeId || (competitors !== null && competitors.length >= 5)}
                            className="shrink-0 rounded-full border border-[#F5B84B]/40 text-[#F5B84B] px-3 py-1 text-xs font-medium hover:bg-[#F5B84B]/10 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                          >
                            {adding === result.placeId ? 'Adding…' : 'Add'}
                          </button>
                        </div>
                      ))
                    )}
                  </div>
                )}
              </div>
            )}
          </div>
        </>
      )}

      {/* Lifetime → Chad upgrade confirmation modal */}
      {showUpgradeFromLifetime && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm px-4">
          <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-8 max-w-md w-full">
            <h3 className="font-serif text-2xl text-white mb-3">Upgrade to Chad</h3>
            <p className="text-gray-400 text-sm leading-relaxed mb-6">
              Your lifetime access ends permanently when you upgrade. You&apos;ll be charged on the schedule you choose below.
            </p>
            <div className="flex justify-start mb-5">
              <GlobeToggle value={billingInterval} onChange={setBillingInterval} />
            </div>
            <p className="text-gray-500 text-sm mb-6">
              {billingInterval === 'annual' ? '$24/mo — billed $288/yr' : '$30/mo — billed monthly'}
            </p>
            <div className="flex gap-3">
              <button
                onClick={() => handleUpgrade('chad')}
                disabled={loadingTier !== null}
                className={`flex-1 text-center bg-[#F5B84B] text-black rounded-full py-3 text-sm font-bold transition-colors ${loadingTier !== null ? 'opacity-70 cursor-not-allowed' : 'hover:bg-[#e5a93b]'}`}
              >
                {loadingTier === 'chad' ? (
                  <span className="inline-flex items-center justify-center gap-2">
                    <Loader2 size={14} className="animate-spin" />
                    Loading...
                  </span>
                ) : 'Confirm upgrade'}
              </button>
              <button
                onClick={() => setShowUpgradeFromLifetime(false)}
                disabled={loadingTier !== null}
                className="flex-1 text-center border border-white/20 text-white rounded-full py-3 text-sm font-medium hover:bg-white/5 transition-colors disabled:opacity-50"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
