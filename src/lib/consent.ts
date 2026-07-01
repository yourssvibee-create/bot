export type Consent = {
  essential: true
  analytics: boolean
  set_at: string
  version: 1
}

export const CONSENT_VERSION = 1 as const
export const CONSENT_KEY = 'cookie_consent_v1'

export function readConsent(): Consent | null {
  if (typeof window === 'undefined') return null
  try {
    const raw = window.localStorage.getItem(CONSENT_KEY)
    if (!raw) return null
    const parsed = JSON.parse(raw) as Partial<Consent>
    if (parsed?.version !== CONSENT_VERSION) return null
    if (typeof parsed.analytics !== 'boolean') return null
    if (typeof parsed.set_at !== 'string') return null
    return {
      essential: true,
      analytics: parsed.analytics,
      set_at: parsed.set_at,
      version: CONSENT_VERSION,
    }
  } catch {
    return null
  }
}

export function writeConsent(analytics: boolean): Consent {
  const consent: Consent = {
    essential: true,
    analytics,
    set_at: new Date().toISOString(),
    version: CONSENT_VERSION,
  }
  if (typeof window !== 'undefined') {
    try {
      window.localStorage.setItem(CONSENT_KEY, JSON.stringify(consent))
    } catch {
      // localStorage may be unavailable (quota, private mode) — fail open
    }
  }
  return consent
}

export function clearConsent(): void {
  if (typeof window === 'undefined') return
  try {
    window.localStorage.removeItem(CONSENT_KEY)
  } catch {
    // noop
  }
}
