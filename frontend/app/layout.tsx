import type { Metadata } from "next";
import "./globals.css";
import { Sidebar } from "@/components/Sidebar";

export const metadata: Metadata = {
  title: "ResolveX — Autonomous Enterprise Resolution Agent",
  description: "ResolveX doesn't just tell employees how to solve a problem. It solves it for them.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="font-sans">
        <div className="flex min-h-screen">
          <Sidebar />
          <main className="flex-1 overflow-y-auto bg-ink-950">{children}</main>
        </div>
      </body>
    </html>
  );
}
