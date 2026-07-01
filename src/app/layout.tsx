import type { Metadata } from "next";
import { Manrope, Fraunces } from "next/font/google";
import "./globals.css";
import ServiceWorkerRegister from "@/components/ServiceWorkerRegister";
import PWAInstallPrompt from "@/components/PWAInstallPrompt";
import ConsentProvider from "@/components/consent/ConsentProvider";

const manrope = Manrope({
  variable: "--font-manrope",
  subsets: ["latin"],
});

const fraunces = Fraunces({
  variable: "--font-fraunces",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: 'Ominvo — AI Review Management for Small Businesses',
  description: 'Aggregate Google reviews, get instant alerts, and reply with AI-drafted responses in one click. Built for salons, restaurants, gyms, and dentists.',
  metadataBase: new URL('https://ominvo.com'),
  icons: {
    icon: [
      { url: '/favicon.svg', type: 'image/svg+xml' },
      { url: '/favicon-32x32.png', sizes: '32x32', type: 'image/png' },
      { url: '/favicon-16x16.png', sizes: '16x16', type: 'image/png' },
    ],
    apple: '/apple-touch-icon.png',
  },
  manifest: '/site.webmanifest',
  themeColor: '#0A0A0A',
  openGraph: {
    title: 'Ominvo — AI Review Management',
    description: 'Manage Google reviews with AI-drafted replies in one click.',
    url: 'https://ominvo.com',
    siteName: 'Ominvo',
    images: [{ url: '/brand/ominvo-logo-stacked.svg', width: 1000, height: 1000 }],
    type: 'website',
  },
  twitter: {
    card: 'summary_large_image',
    title: 'Ominvo',
    description: 'AI review management for small businesses.',
    images: ['/brand/ominvo-logo-stacked.svg'],
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="en"
      className={`${manrope.variable} ${fraunces.variable} h-full`}
    >
      <body className="min-h-full bg-ominvo-black text-white antialiased font-sans">
        <ConsentProvider>
          {children}
        </ConsentProvider>
        <ServiceWorkerRegister />
        <PWAInstallPrompt />
      </body>
    </html>
  );
}
