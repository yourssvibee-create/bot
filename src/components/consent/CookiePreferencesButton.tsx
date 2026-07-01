'use client'

import { useConsent } from './ConsentProvider'

export default function CookiePreferencesButton() {
  const { openPreferences } = useConsent()

  return (
    <button
      type="button"
      onClick={openPreferences}
      className="block text-left text-sm text-gray-400 hover:text-white transition-colors py-0.5"
    >
      Cookie Preferences
    </button>
  )
}
