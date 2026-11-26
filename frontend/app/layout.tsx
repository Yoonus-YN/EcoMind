import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";

export const metadata: Metadata = {
  title: "EcoMind AI | Sri Lanka Energy Intelligence",
  description: "Sri Lanka-localized energy analytics, electricity tariff estimation and AI decision support.",
};

export default function RootLayout({ children }: Readonly<{ children: ReactNode }>) {
  return (
    <html lang="en-LK">
      <body>{children}</body>
    </html>
  );
}
