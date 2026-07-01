import Link from "next/link";
import Image from "next/image";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Privacy Policy — Ominvo",
  description: "How Ominvo collects, uses, and protects your data.",
};

const sections = [
  {
    title: "1. Introduction",
    body: `YoursVibe LLC (operating as Ominvo) ("Ominvo", "we", "us") operates ominvo.com. This policy explains how we collect, use, store, and protect your data. By using Ominvo, you agree to this policy.`,
  },
  {
    title: "2. Information We Collect",
    body: null,
    bullets: [
      "Account data: name, business name, email address, password (hashed by Supabase)",
      "Business data: Google Business Profile information, customer reviews fetched via Google Business Profile API",
      "Payment data: billing info processed by Stripe — we never store card numbers",
      "Usage data: features used, pages visited, timestamps, AI replies generated",
      "Technical data: IP address, browser type, device type, cookies, session tokens",
      "Communications: emails sent via Resend for alerts and notifications",
    ],
  },
  {
    title: "3. How We Use Your Data",
    body: null,
    bullets: [
      "To provide, operate, and improve the Ominvo service",
      "To fetch and display your Google reviews",
      "To generate AI-drafted review replies using Anthropic Claude API",
      "To send review alert emails via Resend",
      "To process subscription payments via Stripe",
      "To authenticate your account via Supabase",
      "To detect and prevent fraud or abuse",
      "To comply with legal obligations",
    ],
  },
  {
    title: "4. Third-Party Services",
    body: "We share data with these processors to operate the service:",
    bullets: [
      "Supabase (database and authentication, USA) — stores user accounts and review data",
      "Stripe (payment processing, USA) — handles all billing and subscription management",
      "Anthropic (AI API, USA) — generates AI review reply drafts; review text is sent to Anthropic to generate responses",
      "Resend (email delivery, USA) — sends review alert and transactional emails",
      "Google (OAuth and Business Profile API) — authenticates users and fetches review data",
    ],
    footer: "We do not sell your personal data to any third party.",
  },
  {
    title: "5. Data Retention",
    body: null,
    bullets: [
      "Account and billing data: retained while your account is active and for 7 years after closure for legal/tax purposes",
      "Review and AI response data: retained while your account is active; deleted within 90 days of account deletion",
      "Usage logs: retained for 24 months",
      "You may request deletion by emailing support@ominvo.com; we will respond within 30 days",
    ],
  },
  {
    title: "6. Cookies and Tracking",
    body: "Ominvo uses two categories of cookies and similar local-storage data. You can review and change your choices at any time via the Cookie Preferences link in the footer.",
    bullets: [
      "Essential: required for the site to function. Includes Supabase authentication session tokens, Cloudflare Turnstile abuse-check tokens, and Stripe checkout session cookies. These cannot be disabled.",
      "Analytics: optional. Anonymous usage data that would help us see which pages and features people actually use. Ominvo runs no analytics scripts today — this toggle stores your choice so it is honoured the moment we add them.",
      "Your choice is stored in your browser's localStorage under the key cookie_consent_v1. No consent data is transmitted to our servers.",
      "If we add new categories of cookies or new processors (for example, a product analytics tool or a marketing pixel), we will bump the consent schema version and re-prompt you for consent — a prior 'accept all' does not carry over to categories that did not exist when you gave it.",
    ],
  },
  {
    title: "7. Data Security",
    body: "We use industry-standard security measures including encrypted connections (HTTPS/TLS), Supabase row-level security, and restricted API access. No system is 100% secure; we will notify you of any breach within 72 hours of discovery.",
  },
  {
    title: "8. Your Rights",
    body: "Depending on your location, you may have rights under GDPR, CCPA, India's DPDP Act 2023, or other applicable laws, including:",
    bullets: [
      "Right to access your data",
      "Right to correct inaccurate data",
      "Right to delete your account and data",
      "Right to data portability",
      "Right to withdraw consent",
    ],
    footer: "To exercise any right, email support@ominvo.com.",
  },
  {
    title: "9. Children's Privacy",
    body: "Ominvo is not intended for users under 18. We do not knowingly collect data from minors.",
  },
  {
    title: "10. International Data Transfers",
    body: "Ominvo is operated from the United States. By using our service, you consent to your data being transferred to and processed in the United States, where data protection laws may differ from your country.",
  },
  {
    title: "11. Changes to This Policy",
    body: "We will notify users of material changes via email or in-app notice at least 14 days before they take effect. Continued use after the effective date constitutes acceptance.",
  },
  {
    title: "12. Contact",
    body: null,
    contact: true,
  },
] as const;

export default function PrivacyPage() {
  return (
    <div className="min-h-screen bg-ominvo-black flex flex-col">
      {/* Nav */}
      <header className="flex items-center justify-between px-6 py-5 md:px-12 border-b border-white/[0.08]">
        <Link href="/">
          <Image
            src="/brand/ominvo-logo-horizontal.svg"
            alt="Ominvo"
            width={140}
            height={36}
            priority
          />
        </Link>
      </header>

      {/* Content */}
      <main className="flex-1 px-6 py-16 md:px-12">
        <div className="max-w-2xl mx-auto">
          <p className="text-xs uppercase tracking-widest text-gray-500 mb-3">Legal</p>
          <h1 className="text-3xl font-semibold text-white mb-2">Privacy Policy</h1>
          <p className="text-gray-500 text-sm mb-12">
            Effective date: July 1, 2026 &nbsp;·&nbsp; Last updated: June 30, 2026
          </p>

          <div className="space-y-10">
            {sections.map((section) => (
              <section key={section.title}>
                <h2 className="text-base font-semibold text-white mb-3">{section.title}</h2>
                {"body" in section && section.body && (
                  <p className="text-gray-300 text-sm leading-relaxed mb-3">{section.body}</p>
                )}
                {"bullets" in section && section.bullets && (
                  <ul className="space-y-1.5 mb-3">
                    {section.bullets.map((item) => (
                      <li key={item} className="flex gap-2 text-gray-300 text-sm leading-relaxed">
                        <span className="text-gray-600 mt-0.5 shrink-0">—</span>
                        <span>{item}</span>
                      </li>
                    ))}
                  </ul>
                )}
                {"footer" in section && section.footer && (
                  <p className="text-gray-300 text-sm leading-relaxed">{section.footer}</p>
                )}
                {"contact" in section && section.contact && (
                  <div className="text-gray-300 text-sm leading-relaxed space-y-1">
                    <p>YoursVibe LLC (operating as Ominvo)</p>
                    <p>
                      Email:{" "}
                      <a
                        href="mailto:support@ominvo.com"
                        className="text-white underline underline-offset-2 hover:text-gray-300 transition-colors"
                      >
                        support@ominvo.com
                      </a>
                    </p>
                    <p>
                      Website:{" "}
                      <a
                        href="https://ominvo.com"
                        className="text-white underline underline-offset-2 hover:text-gray-300 transition-colors"
                      >
                        https://ominvo.com
                      </a>
                    </p>
                  </div>
                )}
              </section>
            ))}
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-white/[0.08] px-6 py-8 md:px-12">
        <div className="max-w-2xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-gray-500">
          <Link href="/" className="hover:text-white transition-colors">
            ← Back to Ominvo
          </Link>
          <div className="flex items-center gap-5">
            <Link href="/privacy" className="text-white">
              Privacy Policy
            </Link>
            <Link href="/terms" className="hover:text-white transition-colors">
              Terms of Service
            </Link>
          </div>
        </div>
      </footer>
    </div>
  );
}
