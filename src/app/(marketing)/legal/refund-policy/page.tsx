import Link from "next/link";
import Image from "next/image";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Refund Policy — Ominvo",
  description:
    "Ominvo refund policy: monthly and annual plans, terminations for cause, chargebacks, and the appeal process.",
};

export default function RefundPolicyPage() {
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
          <h1 className="text-3xl font-semibold text-white mb-2">Refund Policy</h1>
          <p className="text-gray-500 text-sm mb-12">Last updated: June 20, 2026</p>

          <div className="space-y-10">

            <section>
              <h2 className="text-base font-semibold text-white mb-3">Short version</h2>
              <p className="text-gray-300 text-sm leading-relaxed">
                Ominvo subscriptions are non-refundable. You can cancel anytime — your access
                continues through the period you&apos;ve already paid for, and you&apos;re not
                charged again. Terminations for cause have their own appeal process; the original
                payment still isn&apos;t refunded.
              </p>
            </section>

            <section>
              <h2 className="text-base font-semibold text-white mb-3">Monthly plans</h2>
              <p className="text-gray-300 text-sm leading-relaxed">
                Cancel anytime from Settings or by emailing{" "}
                <a
                  href="mailto:support@ominvo.com"
                  className="text-white underline underline-offset-2 hover:text-gray-300 transition-colors"
                >
                  support@ominvo.com
                </a>
                . Your access continues until the end of the period you&apos;ve already paid
                for — no partial refunds, no proration. The next charge simply doesn&apos;t happen.
              </p>
            </section>

            <section>
              <h2 className="text-base font-semibold text-white mb-3">Annual plans</h2>
              <p className="text-gray-300 text-sm leading-relaxed">
                Same non-refundable posture. Annual is a commitment tier — you save 20% versus
                monthly in exchange for paying upfront. There&apos;s no mid-period refund.
                Cancelling stops next year&apos;s renewal; your access continues until the paid
                year ends. See{" "}
                <Link
                  href="/pricing"
                  className="text-white underline underline-offset-2 hover:text-gray-300 transition-colors"
                >
                  pricing
                </Link>{" "}
                for tier details.
              </p>
            </section>

            <section>
              <h2 className="text-base font-semibold text-white mb-3">Free tier (Noob)</h2>
              <p className="text-gray-300 text-sm leading-relaxed">
                Nothing to refund — Noob is free. To cancel, delete your account from Settings.
                Your data is removed per our{" "}
                <Link
                  href="/privacy"
                  className="text-white underline underline-offset-2 hover:text-gray-300 transition-colors"
                >
                  Privacy Policy
                </Link>
                .
              </p>
            </section>

            <section>
              <h2 className="text-base font-semibold text-white mb-3">Terminations for cause</h2>
              <p className="text-gray-300 text-sm leading-relaxed mb-3">
                If we terminate your account for a Terms of Service violation (
                <Link
                  href="/terms"
                  className="text-white underline underline-offset-2 hover:text-gray-300 transition-colors"
                >
                  Section 14 of the Terms
                </Link>
                ), no refund applies — this is stated explicitly in the Terms and you agreed to
                it on sign-up. You have 30 days to appeal via the link in the suspension email.
              </p>
              <p className="text-gray-300 text-sm leading-relaxed">
                If the appeal is approved, your access is restored as a goodwill gesture. The
                original payment is not refunded. Appeal decisions are final.
              </p>
            </section>

            <section>
              <h2 className="text-base font-semibold text-white mb-3">Chargebacks</h2>
              <p className="text-gray-300 text-sm leading-relaxed">
                If you file a chargeback with your bank instead of contacting{" "}
                <a
                  href="mailto:support@ominvo.com"
                  className="text-white underline underline-offset-2 hover:text-gray-300 transition-colors"
                >
                  support@ominvo.com
                </a>{" "}
                first, your account is terminated for cause under{" "}
                <Link
                  href="/terms"
                  className="text-white underline underline-offset-2 hover:text-gray-300 transition-colors"
                >
                  TOS Section 14
                </Link>
                . Filing a chargeback is the loudest possible signal that you don&apos;t want to
                do business with us — we respect that, but it also means we don&apos;t continue
                serving you.
              </p>
            </section>

            <section>
              <h2 className="text-base font-semibold text-white mb-3">How to cancel</h2>
              <p className="text-gray-300 text-sm leading-relaxed mb-3">Two paths:</p>
              <ul className="space-y-1.5 mb-3">
                <li className="flex gap-2 text-gray-300 text-sm leading-relaxed">
                  <span className="text-gray-600 mt-0.5 shrink-0">—</span>
                  <span>Settings → Billing → Cancel Subscription</span>
                </li>
                <li className="flex gap-2 text-gray-300 text-sm leading-relaxed">
                  <span className="text-gray-600 mt-0.5 shrink-0">—</span>
                  <span>
                    Email{" "}
                    <a
                      href="mailto:support@ominvo.com"
                      className="text-white underline underline-offset-2 hover:text-gray-300 transition-colors"
                    >
                      support@ominvo.com
                    </a>{" "}
                    from your account email
                  </span>
                </li>
              </ul>
              <p className="text-gray-300 text-sm leading-relaxed">
                Both work. We don&apos;t make you jump through hoops.
              </p>
            </section>

            <section>
              <h2 className="text-base font-semibold text-white mb-3">Questions</h2>
              <p className="text-gray-300 text-sm leading-relaxed">
                Reach{" "}
                <a
                  href="mailto:support@ominvo.com"
                  className="text-white underline underline-offset-2 hover:text-gray-300 transition-colors"
                >
                  support@ominvo.com
                </a>{" "}
                or visit{" "}
                <Link
                  href="/support"
                  className="text-white underline underline-offset-2 hover:text-gray-300 transition-colors"
                >
                  our support page
                </Link>{" "}
                if anything here is unclear.
              </p>
            </section>

          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-white/[0.08] px-6 py-8 md:px-12">
        <div className="max-w-2xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-gray-500">
          <Link href="/legal" className="hover:text-white transition-colors">
            ← Back to Legal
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
