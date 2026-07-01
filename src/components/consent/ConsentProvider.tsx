'use client'

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react'
import { readConsent, writeConsent, type Consent } from '@/lib/consent'
import CookieBanner from './CookieBanner'
import CookiePreferencesModal from './CookiePreferencesModal'

type ConsentContextValue = {
  consent: Consent | null
  hasConsented: (category: 'essential' | 'analytics') => boolean
  acceptAll: () => void
  rejectAll: () => void
  savePreferences: (analytics: boolean) => void
  openPreferences: () => void
  closePreferences: () => void
  isPreferencesOpen: boolean
}

const ConsentContext = createContext<ConsentContextValue | null>(null)

export function useConsent(): ConsentContextValue {
  const ctx = useContext(ConsentContext)
  if (!ctx) {
    throw new Error('useConsent must be used inside <ConsentProvider>')
  }
  return ctx
}

export default function ConsentProvider({ children }: { children: ReactNode }) {
  const [consent, setConsent] = useState<Consent | null>(null)
  const [hydrated, setHydrated] = useState(false)
  const [isPreferencesOpen, setIsPreferencesOpen] = useState(false)

  // Hydrate from localStorage after mount to avoid SSR mismatch
  useEffect(() => {
    setConsent(readConsent())
    setHydrated(true)
  }, [])

  const acceptAll = useCallback(() => {
    setConsent(writeConsent(true))
    setIsPreferencesOpen(false)
  }, [])

  const rejectAll = useCallback(() => {
    setConsent(writeConsent(false))
    setIsPreferencesOpen(false)
  }, [])

  const savePreferences = useCallback((analytics: boolean) => {
    setConsent(writeConsent(analytics))
    setIsPreferencesOpen(false)
  }, [])

  const openPreferences = useCallback(() => setIsPreferencesOpen(true), [])
  const closePreferences = useCallback(() => setIsPreferencesOpen(false), [])

  const hasConsented = useCallback(
    (category: 'essential' | 'analytics') => {
      if (category === 'essential') return true
      if (!consent) return false
      return consent.analytics
    },
    [consent],
  )

  const value = useMemo<ConsentContextValue>(
    () => ({
      consent,
      hasConsented,
      acceptAll,
      rejectAll,
      savePreferences,
      openPreferences,
      closePreferences,
      isPreferencesOpen,
    }),
    [
      consent,
      hasConsented,
      acceptAll,
      rejectAll,
      savePreferences,
      openPreferences,
      closePreferences,
      isPreferencesOpen,
    ],
  )

  const shouldShowBanner = hydrated && consent === null

  return (
    <ConsentContext.Provider value={value}>
      {children}
      {shouldShowBanner && <CookieBanner />}
      {isPreferencesOpen && <CookiePreferencesModal />}
    </ConsentContext.Provider>
  )
}
