import Link from "next/link";
import Image from "next/image";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Terms of Service — Ominvo",
  description: "The terms and conditions governing your use of Ominvo.",
};

type Section =
  | { title: string; body: string; bullets?: never; footer?: never; contact?: never; allCaps?: never; crossLink?: never }
  | { title: string; body?: string; bullets: readonly string[]; footer?: string; contact?: never; allCaps?: never; crossLink?: { label: string; href: string } }
  | { title: string; body: string; bullets?: never; footer?: never; contact?: never; allCaps: true; crossLink?: never }
  | { title: string; body?: never; bullets?: never; footer?: never; contact: true; allCaps?: never; crossLink?: never };

const sections: Section[] = [
  {
    title: "1. Acceptance of Terms",
    body: "By creating an account or using Ominvo, you agree to these Terms. If you do not agree, do not use the service. These Terms form a binding agreement between you and YoursVibe LLC, a Wyoming LLC, operating under the trade name Ominvo.",
  },
  {
    title: "2. Description of Service",
    body: "Ominvo is a SaaS platform that connects to your Google Business Profile, aggregates customer reviews, sends alert notifications, and uses AI to draft review responses for your approval. Features vary by subscription tier.",
  },
  {
    title: "3. Subscription Tiers",
    bullets: [
      "Noob (Free): 5 AI reply drafts per month, Google reviews, email alerts",
      "Chad ($30/month): AI replies with no monthly limit (subject to fair-use ceilings of 50 per hour and 200 per day), Google reviews, email alerts",
      "GigaChad ($99/month): Everything in Chad, plus SMS alerts, team accounts, competitor tracking, review generation, and AI auto-reply. AI replies have no monthly limit, subject to fair-use ceilings of 80 per hour and 500 per day",
    ],
  },
  {
    title: "4. Usage Limits & Fair Use",
    body: "AI reply generation is subject to per-plan limits to keep the service reliable and to prevent abuse:",
    bullets: [
      "Noob: 5 AI reply drafts per month.",
      "Lifetime: 50 AI reply drafts per month.",
      "Chad: no monthly limit; up to 50 AI replies per hour and 200 per day.",
      "GigaChad: no monthly limit; up to 80 AI replies per hour and 500 per day.",
      "To prevent automated abuse, additional fair-use limits apply per network across all plans. Normal single-business use never approaches them.",
    ],
    footer: "These limits protect service quality for all customers. If you have a legitimate need for higher limits, contact support@ominvo.com.",
    crossLink: { label: "Usage limits explained", href: "/help/billing/usage-limits-and-rate-caps" },
  },
  {
    title: "5. Payment Terms",
    body: "Billing is monthly via Stripe. Your subscription renews automatically on the same date each month. You authorize Ominvo to charge your payment method on file. Prices are in USD. We reserve the right to change pricing with 30 days' notice.",
  },
  {
    title: "6. Refund Policy",
    body: "ALL PAYMENTS ARE FINAL AND NON-REFUNDABLE. We do not offer refunds, credits, or partial refunds for any reason, including but not limited to:",
    bullets: [
      "You did not use the service during the billing period",
      "You used the service partially during the billing period",
      "You forgot to cancel before the renewal date",
      "You were dissatisfied with AI-generated content",
      "Technical issues outside our control",
    ],
    footer:
      "If you wish to stop being charged, you must cancel your subscription before your next renewal date. Cancellation stops future billing but does not entitle you to a refund for the current or any past billing period. This policy applies to all tiers including upgrades and downgrades.",
    crossLink: { label: "Full refund policy", href: "/legal/refund-policy" },
  },
  {
    title: "7. Cancellation",
    body: "You may cancel your subscription at any time from your account settings. Upon cancellation, you retain access to paid features until the end of your current billing period. After that, your account reverts to the Noob (free) tier.",
  },
  {
    title: "8. Acceptable Use",
    body: "You agree not to:",
    bullets: [
      "Use Ominvo for any unlawful purpose",
      "Attempt to access another user's account or data",
      "Reverse-engineer, copy, or resell any part of the service",
      "Use the service to generate spam, fake reviews, or misleading content",
      "Violate Google's Terms of Service or API usage policies",
      "Submit false or misleading information to the AI reply system",
    ],
    footer:
      "We reserve the right to suspend or terminate accounts that violate these terms without refund.",
  },
  {
    title: "9. Google Integration",
    body: "Ominvo connects to Google Business Profile API to fetch your reviews. You are responsible for maintaining your own Google account and complying with Google's Terms of Service. We are not affiliated with or endorsed by Google. If Google revokes API access, some features may be unavailable; this does not entitle you to a refund.",
  },
  {
    title: "10. AI-Generated Content",
    body: "AI reply drafts are generated by Anthropic Claude and are suggestions only. You are solely responsible for reviewing, editing, and posting any reply. We make no warranty that AI-generated content is accurate, appropriate, or legally compliant. Do not post AI replies without review.",
  },
  {
    title: "11. Intellectual Property",
    body: "Ominvo and its design, code, and branding are owned by YoursVibe LLC (operating as Ominvo). Your business data remains yours. You grant Ominvo a limited license to process your data to provide the service. You may not use our branding without written permission.",
  },
  {
    title: "12. Limitation of Liability",
    body: "TO THE MAXIMUM EXTENT PERMITTED BY LAW, OMINVO'S TOTAL LIABILITY FOR ANY CLAIM SHALL NOT EXCEED THE AMOUNT YOU PAID IN THE 3 MONTHS PRECEDING THE CLAIM. WE ARE NOT LIABLE FOR INDIRECT, INCIDENTAL, CONSEQUENTIAL, OR PUNITIVE DAMAGES, LOSS OF PROFITS, LOSS OF DATA, OR BUSINESS INTERRUPTION, EVEN IF ADVISED OF THE POSSIBILITY.",
    allCaps: true,
  },
  {
    title: "13. Disclaimer of Warranties",
    body: `THE SERVICE IS PROVIDED "AS IS" WITHOUT WARRANTY OF ANY KIND. WE DO NOT GUARANTEE UNINTERRUPTED SERVICE, ERROR-FREE OPERATION, OR SPECIFIC RESULTS FROM USING THE SERVICE.`,
    allCaps: true,
  },
  {
    title: "14. Indemnification",
    body: "You agree to indemnify and hold YoursVibe LLC (operating as Ominvo) harmless from any claims, losses, or damages arising from your use of the service, violation of these Terms, or infringement of any third-party rights.",
  },
  {
    title: "15. Termination, Suspension, and Appeals",
    body: "We may suspend or terminate your account immediately, with or without notice, for any violation of these Terms, including but not limited to:",
    bullets: [
      "Filed payment disputes or chargebacks",
      "Submission of spam or fake content, including spam testimonials",
      "Abusive communications directed at our staff or other users",
      "Attempts to evade billing or game subscription pricing",
      "Any violation of the Acceptable Use clause in Section 8",
    ],
    footer:
      "Termination for cause is final. We do not issue refunds on terminated accounts, regardless of any unused portion of your subscription. Section 6 applies. If your account is suspended or terminated, you will receive a notice email containing a link to submit an appeal. Appeals must be submitted within 30 days. We reserve sole discretion to grant or deny reinstatement, and appeal decisions are final. Upon termination, your business data will be deleted per our Privacy Policy, except where we are required to retain records for legal compliance, fraud prevention, or audit purposes following a Terms violation. Retained records remain inaccessible to the terminated account holder. You may also delete your own account voluntarily at any time from your account settings; voluntary deletion is treated under our standard data retention policy.",
  },
  {
    title: "16. Governing Law and Disputes",
    body: "These Terms are governed by the laws of the State of Wyoming, USA, without regard to conflict of law principles. Any disputes will be resolved through binding arbitration under AAA rules in Wyoming. Class action waiver: you agree to resolve disputes individually, not as part of any class.",
  },
  {
    title: "17. Changes to Terms",
    body: "We will notify users of material changes via email at least 14 days before they take effect. Continued use after the effective date constitutes acceptance.",
  },
  {
    title: "18. Contact",
    contact: true,
  },
];

export default function TermsPage() {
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
          <h1 className="text-3xl font-semibold text-white mb-2">Terms of Service</h1>
          <p className="text-gray-500 text-sm mb-12">
            Effective date: July 1, 2026 &nbsp;·&nbsp; Last updated: June 19, 2026
          </p>

          <div className="space-y-10">
            {sections.map((section) => (
              <section key={section.title}>
                <h2 className="text-base font-semibold text-white mb-3">{section.title}</h2>

                {"body" in section && section.body && (
                  <p
                    className={`text-sm leading-relaxed mb-3 ${
                      "allCaps" in section && section.allCaps
                        ? "text-gray-400 font-medium"
                        : "text-gray-300"
                    }`}
                  >
                    {section.body}
                  </p>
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

                {"crossLink" in section && section.crossLink && (
                  <p className="text-gray-300 text-sm leading-relaxed mt-3">
                    <Link
                      href={section.crossLink.href}
                      className="text-white underline underline-offset-2 hover:text-gray-300 transition-colors"
                    >
                      {section.crossLink.label} →
                    </Link>
                  </p>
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
            <Link href="/privacy" className="hover:text-white transition-colors">
              Privacy Policy
            </Link>
            <Link href="/terms" className="text-white">
              Terms of Service
            </Link>
          </div>
        </div>
      </footer>
    </div>
  );
}
