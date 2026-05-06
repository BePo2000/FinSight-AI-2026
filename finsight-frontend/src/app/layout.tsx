import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({
  variable: "--font-inter",
  subsets: ["latin"],
  display: "swap",
});

export const metadata: Metadata = {
  title: "FinSight-AI | لوحة بيانات السوق المالي المصري",
  description:
    "منصة ذكية لمتابعة أسعار الذهب والعملات والأسهم المصرية في الوقت الفعلي — مشروع تخرج 2026",
  keywords: ["FinSight", "EGX", "gold price Egypt", "سعر الذهب", "البورصة المصرية"],
  authors: [{ name: "FinSight-AI Team" }],
  openGraph: {
    title: "FinSight-AI",
    description: "Real-time Egyptian Market Financial Dashboard",
    type: "website",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="ar"
      className={`${inter.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col">{children}</body>
    </html>
  );
}
