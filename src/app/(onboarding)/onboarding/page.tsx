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

    // Get current user email for upsert (required column)
    const { data: { user: currentUser } } = await supabase.auth.getUser()
    if (!currentUser) {
      setLoading(false)
      setError('Session expired. Please log in again.')
      return
    }

    // Upsert: insert if row missing, update if present
    const { error: upsertError } = await supabase
      .from('users')
      .upsert({
        id: userId,
        email: currentUser.email,
        business_name: businessName.trim(),
        business_type: businessType,
      }, { onConflict: 'id' })

    if (upsertError) {
      setLoading(false)
      setError(`Save failed: ${upsertError.message}`)
      return
    }

    // Verify the save actually persisted
    const { data: verify, error: verifyError } = await supabase
      .from('users')
      .select('business_name, business_type')
      .eq('id', userId)
      .single()

    if (verifyError || !verify?.business_name || !verify?.business_type) {
      setLoading(false)
      setError('Save appeared to succeed but data was not persisted. Please try again or contact support.')
      return
    }

    router.push('/dashboard')
  }

  return (
    <div className="min-h-screen bg-[#0A0A0A] flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        <div className="bg-white/5 border border-white/10 rounded-2xl p-8">
          <h1 className="font-serif text-3xl font-semibold text-white mb-2">
            Welcome to Ominvo
          </h1>
          <p className="text-gray-400 text-sm mb-8">
            Let&apos;s set up your business profile
          </p>

          <form onSubmit={handleSubmit} noValidate>
            {/* Business Name */}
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

            {/* Business Type */}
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
                          ? 'border-white bg-white/10'
                          : 'border-white/10 bg-white/5 hover:border-white/30'
                      }`}
                    >
                      <Icon
                        size={20}
                        className={selected ? 'text-white' : 'text-gray-400'}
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
        </div>
      </div>
    </div>
  )
}
