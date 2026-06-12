import Link from 'next/link'
import Image from 'next/image'

export default function SiteFooter() {
  return (
    <footer className="bg-[#0A0A0A] border-t border-white/[0.06]">

      {/* PART 1: MAIN FOOTER GRID */}
      <div className="max-w-7xl mx-auto px-6 md:px-10 pt-16 pb-10">
        <div className="grid grid-cols-1 md:grid-cols-6 gap-12">

          {/* COLUMN 1 — Brand */}
          <div className="md:col-span-1">
            <Image src="/brand/ominvo-logo-horizontal.svg" alt="Ominvo" width={120} height={30} />
            <p className="mt-4 text-sm text-gray-400 italic font-serif leading-relaxed max-w-[200px]">
              AI review management for the businesses Google reviews matter to most.
            </p>
            <a
              href="/waitlist"
              target="_blank"
              rel="noopener noreferrer"
              className="mt-6 inline-flex items-center gap-2 px-5 py-2.5 border border-[#F5B84B]/50 rounded-full text-sm font-medium text-[#F5B84B] hover:bg-[#F5B84B] hover:text-black transition-all duration-300"
            >
              JOIN THE WAITLIST →
            </a>
          </div>

          {/* COLUMN 2 — Product */}
          <div className="space-y-3">
            <p className="text-xs font-semibold uppercase tracking-[0.16em] text-gray-400 mb-5 pb-2 border-b border-white/[0.06]">Product</p>
            <a href="/features/instant-alerts" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Instant Alerts</a>
            <a href="/features/ai-replies" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">AI Replies</a>
            <a href="/features/analytics-dashboard" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Analytics Dashboard</a>
            <a href="/features/smart-filters" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Smart Filters</a>
            <a href="/features/alert-preferences" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Alert Preferences</a>
            <a href="#" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">
              Review Generation
              <span className="ml-2 text-[9px] font-bold tracking-wide text-[#F5B84B] bg-[#F5B84B]/10 border border-[#F5B84B]/20 px-1.5 py-0.5 rounded-full align-middle">SOON</span>
            </a>
            <a href="#" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">
              Competitor Tracking
              <span className="ml-2 text-[9px] font-bold tracking-wide text-[#F5B84B] bg-[#F5B84B]/10 border border-[#F5B84B]/20 px-1.5 py-0.5 rounded-full align-middle">SOON</span>
            </a>
          </div>

          {/* COLUMN 3 — Industries */}
          <div className="space-y-3">
            <p className="text-xs font-semibold uppercase tracking-[0.16em] text-gray-400 mb-5 pb-2 border-b border-white/[0.06]">Industries</p>
            <a href="/industries/salons" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Salons &amp; Barbers</a>
            <a href="/industries/restaurants" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Restaurants &amp; Cafes</a>
            <a href="/industries/gyms" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Gyms &amp; Studios</a>
            <a href="/industries/dental" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Dental Offices</a>
            <a href="/industries/med-spas" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Med Spas</a>
            <a href="/industries/auto-services" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Auto Services</a>
            <a href="/industries/home-services" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Home Services</a>
          </div>

          {/* COLUMN 4 — Resources */}
          <div className="space-y-3">
            <p className="text-xs font-semibold uppercase tracking-[0.16em] text-gray-400 mb-5 pb-2 border-b border-white/[0.06]">Resources</p>
            <a href="#how-it-works" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">How it works</a>
            <Link href="/pricing" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Pricing</Link>
            <Link href="/roi-calculator" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">ROI Calculator</Link>
            <Link href="/why-us" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Why Ominvo</Link>
            <a href="#" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Review Reply Playbook</a>
            <a href="#" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Help Center</a>
            <Link href="/status" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Status</Link>
            <Link href="/changelog" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">
              Changelog
              <span className="ml-2 text-[9px] font-bold tracking-wide text-gray-300 bg-white/5 border border-white/10 px-1.5 py-0.5 rounded-full align-middle">NEW</span>
            </Link>
          </div>

          {/* COLUMN 5 — Policies */}
          <div className="space-y-3">
            <p className="text-xs font-semibold uppercase tracking-[0.16em] text-gray-400 mb-5 pb-2 border-b border-white/[0.06]">Policies</p>
            <Link href="/privacy" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Privacy Policy</Link>
            <Link href="/terms" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Terms of Service</Link>
            <Link href="/security" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Security</Link>
            <Link href="/acceptable-use" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Acceptable Use</Link>
            <Link href="/legal" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Legal Hub</Link>
          </div>

          {/* COLUMN 6 — Company */}
          <div className="space-y-3">
            <p className="text-xs font-semibold uppercase tracking-[0.16em] text-gray-400 mb-5 pb-2 border-b border-white/[0.06]">Company</p>
            <a href="/about" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">About</a>
            <Link href="/blog" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Blog</Link>
            <Link href="/help" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Help center</Link>
            <a href="#faq" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">FAQ</a>
            <a href="mailto:support@ominvo.com" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Contact</a>
            <a href="mailto:support@ominvo.com" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Support</a>
            <a href="#" className="block text-sm text-gray-400 hover:text-white transition-colors py-0.5">Affiliate Program</a>
          </div>
        </div>
      </div>

      {/* PART 2: BOTTOM BAR */}
      <div className="max-w-7xl mx-auto px-6 md:px-10 py-6 border-t border-white/[0.06] flex flex-col md:flex-row items-center justify-between gap-4">
        {/* Social icons */}
        <div className="flex items-center gap-3">
          <a
            href="https://x.com/omin_vo"
            target="_blank"
            rel="noopener noreferrer"
            className="w-9 h-9 rounded-full border border-white/[0.1] flex items-center justify-center text-gray-400 hover:text-white hover:border-white/30 transition-colors"
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor">
              <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/>
            </svg>
          </a>
          <a
            href="https://www.facebook.com/profile.php?id=61590082452014"
            target="_blank"
            rel="noopener noreferrer"
            className="w-9 h-9 rounded-full border border-white/[0.1] flex items-center justify-center text-gray-400 hover:text-white hover:border-white/30 transition-colors"
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor">
              <path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/>
            </svg>
          </a>
          <a
            href="https://www.instagram.com/omin_vo/"
            target="_blank"
            rel="noopener noreferrer"
            className="w-9 h-9 rounded-full border border-white/[0.1] flex items-center justify-center text-gray-400 hover:text-white hover:border-white/30 transition-colors"
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor">
              <path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zM12 0C8.741 0 8.333.014 7.053.072 2.695.272.273 2.69.073 7.052.014 8.333 0 8.741 0 12c0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98C8.333 23.986 8.741 24 12 24c3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98C15.668.014 15.259 0 12 0zm0 5.838a6.162 6.162 0 1 0 0 12.324 6.162 6.162 0 0 0 0-12.324zM12 16a4 4 0 1 1 0-8 4 4 0 0 1 0 8zm6.406-11.845a1.44 1.44 0 1 0 0 2.881 1.44 1.44 0 0 0 0-2.881z"/>
            </svg>
          </a>
          <a
            href="https://in.pinterest.com/ominvo/"
            target="_blank"
            rel="noopener noreferrer"
            className="w-9 h-9 rounded-full border border-white/[0.1] flex items-center justify-center text-gray-400 hover:text-white hover:border-white/30 transition-colors"
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor">
              <path d="M12 0C5.373 0 0 5.373 0 12c0 5.084 3.163 9.426 7.627 11.174-.105-.949-.2-2.405.042-3.441.218-.937 1.407-5.965 1.407-5.965s-.359-.719-.359-1.782c0-1.668.967-2.914 2.171-2.914 1.023 0 1.518.769 1.518 1.69 0 1.029-.655 2.568-.994 3.995-.283 1.194.599 2.169 1.777 2.169 2.133 0 3.772-2.249 3.772-5.495 0-2.873-2.064-4.882-5.012-4.882-3.414 0-5.418 2.561-5.418 5.207 0 1.031.397 2.138.893 2.738a.36.36 0 0 1 .083.345l-.333 1.36c-.053.22-.174.267-.402.161-1.499-.698-2.436-2.889-2.436-4.649 0-3.785 2.75-7.262 7.929-7.262 4.163 0 7.398 2.967 7.398 6.931 0 4.136-2.607 7.464-6.227 7.464-1.216 0-2.359-.632-2.75-1.378l-.748 2.853c-.271 1.043-1.002 2.35-1.492 3.146C9.57 23.812 10.763 24 12 24c6.627 0 12-5.373 12-12S18.627 0 12 0z"/>
            </svg>
          </a>
        </div>

        {/* Copyright */}
        <p className="text-xs text-gray-500 text-center">
          © 2026 <span className="font-semibold text-gray-400">YoursVibe LLC</span>. Ominvo is a DBA of YoursVibe LLC. All rights reserved.
        </p>

        {/* Locale */}
        <div className="flex items-center gap-2 px-3 py-1.5 border border-white/[0.08] rounded-full text-xs text-gray-400">
          <span>🇺🇸</span>
          <span>United States · English</span>
        </div>
      </div>

      {/* PART 3: DISCLOSURES */}
      <div className="max-w-7xl mx-auto px-6 md:px-10 py-8 border-t border-white/[0.04]">
        <p className="text-[10px] font-bold uppercase tracking-[0.18em] text-gray-500 mb-6">Important Disclosures</p>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-x-16 gap-y-5">
          <div className="flex items-start gap-3">
            <span className="text-[#F5B84B] text-xs font-bold flex-shrink-0 mt-0.5">1</span>
            <p className="text-xs text-gray-500 leading-relaxed">
              Ominvo is an independent software product and is not affiliated with, endorsed by, or sponsored by Google LLC. Google, Google Business Profile, and the Google logo are trademarks of <span className="text-gray-400 underline">Google LLC</span>.
            </p>
          </div>
          <div className="flex items-start gap-3">
            <span className="text-[#F5B84B] text-xs font-bold flex-shrink-0 mt-0.5">2</span>
            <p className="text-xs text-gray-500 leading-relaxed">
              Ominvo connects to your Google Business Profile via the official Google OAuth API. Your Google credentials are never transmitted to or stored on Ominvo servers. See our <span className="text-gray-400 underline">Security overview</span>.
            </p>
          </div>
          <div className="flex items-start gap-3">
            <span className="text-[#F5B84B] text-xs font-bold flex-shrink-0 mt-0.5">3</span>
            <p className="text-xs text-gray-500 leading-relaxed">
              AI replies are generated using third-party large language model providers and reviewed by you before posting. Ominvo does not auto-post replies without owner approval unless explicitly enabled in your account settings.
            </p>
          </div>
          <div className="flex items-start gap-3">
            <span className="text-[#F5B84B] text-xs font-bold flex-shrink-0 mt-0.5">4</span>
            <p className="text-xs text-gray-500 leading-relaxed">
              Statistics on reply rates, response times, and customer behavior reference public research by <span className="text-gray-400 underline">BrightLocal</span>, <span className="text-gray-400 underline">ReviewTrackers</span>, and the Harvard Business Review. Outcomes vary by industry, location, and review volume.
            </p>
          </div>
          <div className="flex items-start gap-3">
            <span className="text-[#F5B84B] text-xs font-bold flex-shrink-0 mt-0.5">5</span>
            <p className="text-xs text-gray-500 leading-relaxed">
              Beta pricing of $30/month for the Pro plan is locked for the lifetime of the account for the first ten waitlist customers. Subsequent customers may be subject to standard pricing announced at general availability.
            </p>
          </div>
          <div className="flex items-start gap-3">
            <span className="text-[#F5B84B] text-xs font-bold flex-shrink-0 mt-0.5">6</span>
            <p className="text-xs text-gray-500 leading-relaxed">
              Payments are processed by <span className="text-gray-400 underline">Stripe</span>. Ominvo does not store full card details. All payments are final and non-refundable. Cancel anytime from your account to stop future billing.
            </p>
          </div>
        </div>

        {/* Very bottom */}
        <div className="mt-8 pt-6 border-t border-white/[0.04] flex flex-col md:flex-row items-start md:items-center justify-between gap-2">
          <div>
            <p className="text-xs font-semibold text-gray-400">YoursVibe LLC</p>
            <p className="text-xs text-gray-500">
              Registered in Wyoming, USA ·{' '}
              <a href="mailto:support@ominvo.com" className="hover:text-gray-300 transition-colors">support@ominvo.com</a>
            </p>
          </div>
          <div className="flex items-center gap-4">
            <Link href="/privacy" className="text-xs text-gray-500 hover:text-gray-300 transition-colors">Privacy Policy</Link>
            <Link href="/terms" className="text-xs text-gray-500 hover:text-gray-300 transition-colors">Terms of Service</Link>
          </div>
        </div>
      </div>
    </footer>
  )
}
