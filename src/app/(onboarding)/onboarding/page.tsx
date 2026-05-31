'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { createClient } from '@/lib/supabase/client'
import { Scissors, UtensilsCrossed, Dumbbell, Stethoscope, Building2 } from 'lucide-react'

type BusinessType = 'salon' | 'restaurant' | 'gym' | 'dentist' | 'other'

const BUSINESS_TYPES: { value: BusinessType; label: string; Icon: React.ElementType }[] = [
  { value: 'salon', label: 'Salon', Icon: Scissors },
  { value: 'restaurant', label: 'Restaurant', Icon: UtensilsCrossed },
  { value: 'gym', label: 'Gym', Icon: Dumbbell },
  { value: 'dentist', label: 'Dentist', Icon: Stethoscope },
  { value: 'other', label: 'Other', Icon: Building2 },
]

export default function OnboardingPage() {
  const router = useRouter()
  const [userId, setUserId] = useState<string | null>(null)
  const [businessName, setBusinessName] = useState('')
  const [businessType, setBusinessType] = useState<BusinessType | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState(false)

  useEffect(() => {
    const supabase = createClient()
    supabase.auth.getUser().then(({ data: { user } }) => {
      if (!user) {
        router.push('/login')
      } else {
        setUserId(user.id)
      }
    })
  }, [router])

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!businessName.trim() || !businessType || !userId) return

    setLoading(true)
    setError('')
    const supabase = createClient()

    // Find this user's business via business_members
    const { data: membership, error: memberError } = await supabase
      .from('business_members')
      .select('business_id')
      .eq('user_id', userId)
      .single()

    if (memberError || !membership) {
      setLoading(false)
      setError('No business found for this account. Please contact support.')
      return
    }

    const businessId = membership.business_id as string

    // Update the business row
    const { error: businessUpdateError } = await supabase
      .from('businesses')
      .update({
        name: businessName.trim(),
        business_type: businessType,
      })
      .eq('id', businessId)

    if (businessUpdateError) {
      setLoading(false)
      setError(`Save failed: ${businessUpdateError.message}`)
      return
    }

    // Also update users.business_name + business_type for backwards compat (deprecated, but still read in some places)
    await supabase
      .from('users')
      .update({
        business_name: businessName.trim(),
        business_type: businessType,
      })
      .eq('id', userId)

    // Verify the save actually persisted
    const { data: verify, error: verifyError } = await supabase
      .from('businesses')
      .select('name, business_type')
      .eq('id', businessId)
      .single()

    if (verifyError || !verify?.name || !verify?.business_type) {
      setLoading(false)
      setError('Save appeared to succeed but data was not persisted. Please try again or contact support.')
      return
    }

    setSuccess(true)
    setTimeout(() => router.push('/dashboard'), 1800)
  }

  if (success) {
    return (
      <div className="min-h-screen bg-[#0A0A0A] flex items-center justify-center p-4">
        <div className="w-full max-w-md text-center">
          <div className="w-16 h-16 rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/20 flex items-center justify-center mx-auto mb-6">
            <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#F5B84B" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <polyline points="20 6 9 17 4 12"/>
            </svg>
          </div>
          <h2 className="font-serif text-2xl font-semibold text-white mb-2">You&apos;re all set</h2>
          <p className="text-gray-400 text-sm">Taking you to your dashboard...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-[#0A0A0A] flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        <div className="bg-white/5 border border-white/10 rounded-2xl p-8">
          <div className="mb-8">
            <div className="w-10 h-10 rounded-full bg-[#F5B84B]/10 border border-[#F5B84B]/20 flex items-center justify-center mb-5">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#F5B84B" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 17l10 5 10-5"/><path d="M2 12l10 5 10-5"/>
              </svg>
            </div>
            <h1 className="font-serif text-3xl font-semibold text-white mb-2">
              Let&apos;s set up your Ominvo
            </h1>
            <p className="text-gray-400 text-sm">
              30 seconds. No card needed. You&apos;re in control from day one.
            </p>
          </div>

          <form onSubmit={handleSubmit} noValidate>
            <div className="mb-6">
              <label htmlFor="business-name" className="block text-sm text-gray-400 mb-1.5">
                Business Name
              </label>
              <input
                id="business-name"
                type="text"
                value={businessName}
                onChange={(e) => setBusinessName(e.target.value)}
                required
                placeholder="e.g. Sunset Salon"
                className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-white text-sm placeholder-gray-600 focus:outline-none focus:border-white/30 transition-colors"
              />
            </div>

            <div className="mb-8">
              <p className="text-sm text-gray-400 mb-3">Business Type</p>
              <div className="grid grid-cols-2 gap-3">
                {BUSINESS_TYPES.map(({ value, label, Icon }) => {
                  const selected = businessType === value
                  return (
                    <button
                      key={value}
                      type="button"
                      onClick={() => setBusinessType(value)}
                      className={`flex flex-col items-center gap-2 p-4 rounded-xl border cursor-pointer transition-all duration-150 ${
                        value === 'other' ? 'col-span-2' : ''
                      } ${
                        selected
                          ? 'border-[#F5B84B]/60 bg-[#F5B84B]/10'
                          : 'border-white/10 bg-white/5 hover:border-white/20'
                      }`}
                    >
                      <Icon
                        size={20}
                        className={selected ? 'text-[#F5B84B]' : 'text-gray-400'}
                      />
                      <span className={`text-sm font-medium ${selected ? 'text-white' : 'text-gray-400'}`}>
                        {label}
                      </span>
                    </button>
                  )
                })}
              </div>
            </div>

            {error && (
              <p className="text-red-400 text-sm mb-4">{error}</p>
            )}

            <button
              type="submit"
              disabled={!businessName.trim() || !businessType || loading}
              className="w-full bg-white text-black rounded-full py-3 text-sm font-medium hover:bg-gray-100 transition-opacity disabled:opacity-40 disabled:cursor-not-allowed"
            >
              {loading ? 'Saving...' : 'Continue'}
            </button>
          </form>

          <div className="mt-8 pt-6 border-t border-white/[0.08] space-y-3">
            <p className="text-gray-500 text-xs font-medium uppercase tracking-wider mb-4">What happens next</p>
            {[
              { icon: '01', text: 'Your dashboard is ready instantly — no waiting.' },
              { icon: '02', text: 'Connect Google Business when your profile is verified.' },
              { icon: '03', text: 'AI drafts replies to every review in your voice.' },
            ].map(({ icon, text }) => (
              <div key={icon} className="flex items-start gap-3">
                <span className="text-[#F5B84B] text-xs font-mono font-semibold flex-shrink-0 mt-0.5">{icon}</span>
                <p className="text-gray-500 text-sm">{text}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
