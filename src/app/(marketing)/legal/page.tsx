import Link from "next/link";
import Image from "next/image";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Legal — Ominvo",
  description:
    "Legal documents for Ominvo including Privacy Policy, Terms of Service, Security overview, and Acceptable Use Policy.",
};

const docs = [
  {
    title: "Privacy Policy",
    description: "How we collect, use, and protect your data.",
    href: "/privacy",
  },
  {
    title: "Terms of Service",
    description: "The rules and conditions governing your use of Ominvo.",
    href: "/terms",
  },
  {
    title: "Security Overview",
    description: "How we protect your account, credentials, and business data.",
    href: "/security",
  },
  {
    title: "Acceptable Use Policy",
    description: "What you may and may not do using Ominvo.",
    href: "/acceptable-use",
  },
  {
    title: "Refund Policy",
    description: "Non-refundable subscriptions, cancellation, and the appeal process.",
    href: "/legal/refund-policy",
  },
];

export default function LegalPage() {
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
          <h1 className="text-3xl font-semibold text-white mb-3">Legal Information</h1>
          <p className="text-gray-500 text-sm mb-12">
            All legal documents governing your use of Ominvo and how we handle your data.
          </p>

          <div className="space-y-3">
            {docs.map((doc) => (
              <div
                key={doc.href}
                className="bg-[#161616] border border-white/[0.08] rounded-2xl p-6 flex justify-between items-center"
              >
                <div>
                  <p className="text-white font-medium">{doc.title}</p>
                  <p className="text-gray-500 text-sm mt-1">{doc.description}</p>
                </div>
                <Link
                  href={doc.href}
                  className="text-[#F5B84B] text-sm shrink-0 ml-6 hover:text-[#F5B84B]/80 transition-colors"
                >
                  Read →
                </Link>
              </div>
            ))}
          </div>

          <p className="text-gray-500 text-sm mt-10">
            Questions about any of these documents? Email{" "}
            <a
              href="mailto:support@ominvo.com"
              className="text-gray-400 underline underline-offset-2 hover:text-white transition-colors"
            >
              support@ominvo.com
            </a>
          </p>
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
