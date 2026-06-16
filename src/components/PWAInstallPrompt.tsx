'use client'

import { useEffect, useState } from 'react'
import { Share, X, Download } from 'lucide-react'

interface BeforeInstallPromptEvent extends Event {
  readonly platforms: string[]
  readonly userChoice: Promise<{ outcome: 'accepted' | 'dismissed'; platform: string }>
  prompt(): Promise<void>
}

const DISMISSED_KEY = 'ominvo_install_dismissed_at'
const DISMISS_COOLDOWN_DAYS = 7

function isWithinCooldown(timestamp: number): boolean {
  const now = Date.now()
  const cooldownMs = DISMISS_COOLDOWN_DAYS * 24 * 60 * 60 * 1000
  return now - timestamp < cooldownMs
}

function detectIOS(): boolean {
  if (typeof window === 'undefined') return false
  const ua = window.navigator.userAgent.toLowerCase()
  const isIOSDevice = /iphone|ipad|ipod/.test(ua)
  // Exclude in-app browsers (FB, IG, Twitter) where Add to Home Screen does not work
  const isInAppBrowser = /fban|fbav|instagram|twitter|line/.test(ua)
  return isIOSDevice && !isInAppBrowser
}

function detectInstalled(): boolean {
  if (typeof window === 'undefined') return false
  if (window.matchMedia('(display-mode: standalone)').matches) return true
  // iOS Safari standalone flag
  if ((window.navigator as unknown as { standalone?: boolean }).standalone === true) return true
  return false
}

export default function PWAInstallPrompt() {
  const [mounted, setMounted] = useState(false)
  const [deferredPrompt, setDeferredPrompt] = useState<BeforeInstallPromptEvent | null>(null)
  const [isIOS, setIsIOS] = useState(false)
  const [isInstalled, setIsInstalled] = useState(false)
  const [hidden, setHidden] = useState(false)

  useEffect(() => {
    setMounted(true)

    if (detectInstalled()) {
      setIsInstalled(true)
      return
    }

    // Check dismissal cooldown
    try {
      const dismissedAt = window.localStorage.getItem(DISMISSED_KEY)
      if (dismissedAt && isWithinCooldown(parseInt(dismissedAt, 10))) {
        setHidden(true)
      }
    } catch {
      // localStorage unavailable (private mode, etc.) — fall through, show prompt
    }

    setIsIOS(detectIOS())

    const handler = (e: Event) => {
      e.preventDefault()
      setDeferredPrompt(e as BeforeInstallPromptEvent)
    }

    const installedHandler = () => {
      setIsInstalled(true)
      setDeferredPrompt(null)
    }

    window.addEventListener('beforeinstallprompt', handler)
    window.addEventListener('appinstalled', installedHandler)

    return () => {
      window.removeEventListener('beforeinstallprompt', handler)
      window.removeEventListener('appinstalled', installedHandler)
    }
  }, [])

  const handleInstall = async () => {
    if (!deferredPrompt) return
    try {
      await deferredPrompt.prompt()
      const choice = await deferredPrompt.userChoice
      if (choice.outcome === 'accepted') {
        setIsInstalled(true)
      }
    } catch (err) {
      console.error('Install prompt failed:', err)
    } finally {
      setDeferredPrompt(null)
    }
  }

  const handleDismiss = () => {
    try {
      window.localStorage.setItem(DISMISSED_KEY, Date.now().toString())
    } catch {
      // ignore — will just re-show next session
    }
    setHidden(true)
  }

  // Hydration guard
  if (!mounted) return null
  if (isInstalled) return null
  if (hidden) return null

  // Show iOS instructions if iOS Safari and no native prompt is firing
  if (isIOS) {
    return (
      <div className="fixed bottom-4 left-4 right-4 z-50 sm:left-auto sm:right-4 sm:max-w-sm">
        <div className="rounded-xl border border-white/10 bg-ominvo-black/95 p-4 shadow-2xl backdrop-blur">
          <div className="flex items-start gap-3">
            <div className="flex-1">
              <div className="flex items-center gap-2 mb-1">
                <Share className="h-4 w-4 text-amber-400" aria-hidden="true" />
                <p className="text-sm font-semibold text-white">Install Ominvo</p>
              </div>
              <p className="text-xs text-white/70 leading-relaxed">
                Tap the Share icon at the bottom of Safari, then choose <span className="text-white">Add to Home Screen</span>.
              </p>
            </div>
            <button
              type="button"
              onClick={handleDismiss}
              className="shrink-0 rounded-md p-1 text-white/50 hover:bg-white/10 hover:text-white transition"
              aria-label="Dismiss install prompt"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        </div>
      </div>
    )
  }

  // Show Install button if Chrome/Android/Edge fired beforeinstallprompt
  if (deferredPrompt) {
    return (
      <div className="fixed bottom-4 left-4 right-4 z-50 sm:left-auto sm:right-4 sm:max-w-sm">
        <div className="rounded-xl border border-white/10 bg-ominvo-black/95 p-4 shadow-2xl backdrop-blur">
          <div className="flex items-start gap-3">
            <div className="flex-1">
              <p className="text-sm font-semibold text-white mb-1">Install Ominvo</p>
              <p className="text-xs text-white/70 leading-relaxed mb-3">
                Add to your home screen for one-tap access. Works offline.
              </p>
              <button
                type="button"
                onClick={handleInstall}
                className="inline-flex items-center gap-1.5 rounded-md bg-amber-400 px-3 py-1.5 text-xs font-semibold text-ominvo-black hover:bg-amber-300 transition"
              >
                <Download className="h-3.5 w-3.5" />
                Install
              </button>
            </div>
            <button
              type="button"
              onClick={handleDismiss}
              className="shrink-0 rounded-md p-1 text-white/50 hover:bg-white/10 hover:text-white transition"
              aria-label="Dismiss install prompt"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        </div>
      </div>
    )
  }

  // Otherwise (desktop Firefox, Safari macOS, etc.) — render nothing
  return null
}
