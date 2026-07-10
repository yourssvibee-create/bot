import Link from "next/link";
import Image from "next/image";
import type { Metadata } from "next";
import { Shield, Lock, Server, Eye, Bell, Key, ShieldCheck } from "lucide-react";

export const metadata: Metadata = {
  title: "Security — Ominvo",
  description:
    "How Ominvo protects your Google credentials, business data, and account security.",
};

const sections = [
  {
    icon: Key,
    title: "Your Google credentials are never stored",
    body: "When you connect your Google Business Profile, authentication happens directly between your browser and Google via OAuth 2.0. Ominvo receives an access token only — your Google username and password are never transmitted to or stored on our servers at any point.",
  },
  {
    icon: Lock,
    title: "All data is encrypted in transit and at rest",
    body: "Every connection between your browser and Ominvo is encrypted via HTTPS/TLS. Your account data, review data, and AI responses are stored in Supabase with encryption at rest. We use industry-standard AES-256 encryption for stored data.",
  },
  {
    icon: Server,
    title: "Your data is isolated from other businesses",
    body: "Ominvo uses Supabase row-level security (RLS) on every table. This means database queries are enforced at the row level — your reviews, AI responses, and account settings are mathematically inaccessible to any other Ominvo user, even in the event of an application-level bug.",
  },
  {
    icon: ShieldCheck,
    title: "Your browser rejects common attack patterns",
    body: (
      <>
        <p className="text-gray-300 text-sm leading-relaxed">
          Every response Ominvo serves — every page, every API endpoint — carries a set of HTTP security headers that instruct your browser to reject a class of attacks even if we ship a bug that would otherwise expose you. Layered defense: RLS at the database, headers at the browser.
        </p>
        <p className="text-gray-300 text-sm leading-relaxed mt-3">
          Shipped on all routes: <strong>X-Frame-Options: DENY</strong> (nothing embeds Ominvo in an iframe, preventing clickjacking), <strong>X-Content-Type-Options: nosniff</strong> (blocks MIME-type confusion attacks), <strong>Referrer-Policy: strict-origin-when-cross-origin</strong> (limits what external sites learn about which Ominvo pages you visit), and <strong>Permissions-Policy</strong> (denies camera, microphone, and geolocation access — Ominvo has no product feature that needs any of them).
        </p>
        <p className="text-gray-300 text-sm leading-relaxed mt-3">
          We also ship a <strong>Content-Security-Policy</strong> header that constrains what scripts, styles, images, and network calls the browser will honor. It&apos;s currently in report-only mode while we monitor for legitimate origins we may have missed — a defensive rollout pattern so we don&apos;t accidentally break a feature by locking down too aggressively. Once we&apos;re confident the allowlist is complete, we flip it to enforcing mode.
        </p>
        <p className="text-gray-300 text-sm leading-relaxed mt-3">
          You can verify all of this yourself. Open your browser&apos;s developer tools on any Ominvo page — every header named above will be present in the response.
        </p>
      </>
    ),
  },
  {
    icon: Eye,
    title: "AI processing is review-text only",
    body: "When you generate an AI reply draft, only the text of the review is sent to Anthropic's API. Your business name, email address, payment details, and account information are never included in AI processing requests. Anthropic's data usage policies apply to this data.",
  },
  {
    icon: Shield,
    title: "Payment data never touches our servers",
    body: "All billing and payment processing is handled entirely by Stripe. Ominvo never sees, stores, or logs your card number, CVV, or full billing details. Our servers only receive a Stripe customer ID and subscription status.",
  },
  {
    icon: Bell,
    title: "Breach notification within 72 hours",
    body: "In the event of a confirmed security breach affecting your data, we will notify you by email within 72 hours of discovery, in accordance with standard data breach notification requirements. We will include the nature of the breach, data affected, and steps we have taken.",
  },
];

export default function SecurityPage() {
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
          <p className="text-xs uppercase tracking-widest text-gray-500 mb-3">Security</p>
          <h1 className="text-3xl font-semibold text-white mb-3">How we protect your business</h1>
          <p className="text-gray-500 text-sm mb-2">
            You&apos;re trusting us with your Google Business Profile and customer review data. Here is exactly what we do to protect it.
          </p>
          <p className="text-gray-600 text-xs mb-12">Last reviewed: July 1, 2026</p>

          <div>
            {sections.map((section) => {
              const Icon = section.icon;
              return (
                <div key={section.title} className="mt-8">
                  <div className="flex items-center gap-3 mb-2">
                    <Icon className="text-[#F5B84B] shrink-0" size={18} />
                    <h2 className="text-white font-semibold text-base">{section.title}</h2>
                  </div>
                  {typeof section.body === "string" ? (
                    <p className="text-gray-300 text-sm leading-relaxed pl-[30px]">{section.body}</p>
                  ) : (
                    <div className="pl-[30px]">{section.body}</div>
                  )}
                </div>
              );
            })}
          </div>

          <div className="w-full h-px bg-white/[0.06] my-10" />

          <div>
            <h2 className="text-white font-semibold mb-3">Report a security issue</h2>
            <p className="text-gray-300 text-sm leading-relaxed">
              If you discover a security vulnerability in Ominvo, please email{" "}
              <a
                href="mailto:support@ominvo.com"
                className="text-white underline underline-offset-2 hover:text-gray-300 transition-colors"
              >
                support@ominvo.com
              </a>{" "}
              with the subject line &ldquo;Security Disclosure&rdquo;. We will respond within 48 hours. Please do not publicly disclose vulnerabilities before we have had a chance to address them.
            </p>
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
            <Link href="/terms" className="hover:text-white transition-colors">
              Terms of Service
            </Link>
          </div>
        </div>
      </footer>
    </div>
  );
}
