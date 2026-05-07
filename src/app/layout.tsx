import type { Metadata } from "next";
import { Manrope, Fraunces } from "next/font/google";
import "./globals.css";

const manrope = Manrope({
  variable: "--font-manrope",
  subsets: ["latin"],
});

const fraunces = Fraunces({
  variable: "--font-fraunces",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Ominvo — Turn customer voices into growth",
  description: "AI review management for small businesses. Respond faster, rank higher, grow smarter.",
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
        {children}
      </body>
    </html>
  );
}
