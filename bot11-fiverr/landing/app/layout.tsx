import type { Metadata } from "next";
import type { ReactNode } from "react";

export const metadata: Metadata = {
  title: "Bot 14 — Services",
  description: "Done-for-you deliverables backed by the Ominvo stack.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body
        style={{
          margin: 0,
          fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif",
          background: "#0b0f17",
          color: "#f5f7fa",
        }}
      >
        {children}
      </body>
    </html>
  );
}
