import type { Metadata } from "next";
import type { ReactNode } from "react";

export const metadata: Metadata = {
  title: "Agent-Ready UI Quality Evaluator",
  description: "Design token enforcement, WCAG 2.1 contrast checks, and anti-AI-slop accessibility audits.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body
        style={{
          fontFamily: "system-ui, sans-serif",
          margin: 0,
          background: "var(--surface-bg, #0f172a)",
          color: "var(--text-primary, #f8fafc)",
        }}
      >
        {children}
      </body>
    </html>
  );
}
