"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const NAV_ITEMS = [
  { href: "/", label: "Employee Chat", icon: "💬" },
  { href: "/activity", label: "Live Agent Activity", icon: "⚡" },
  { href: "/approvals", label: "Approval Center", icon: "🛡️" },
  { href: "/admin", label: "Admin / System View", icon: "📊" },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="flex h-screen w-64 shrink-0 flex-col border-r border-ink-700 bg-ink-900">
      <div className="flex items-center gap-2 border-b border-ink-700 px-6 py-5">
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-accent-500 text-sm font-bold text-white shadow-glow">
          R
        </div>
        <div>
          <div className="text-sm font-bold tracking-wide text-white">ResolveX</div>
          <div className="text-[11px] text-slate-400">Enterprise Resolution Agent</div>
        </div>
      </div>

      <nav className="flex-1 space-y-1 px-3 py-4">
        {NAV_ITEMS.map((item) => {
          const active = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${
                active ? "bg-accent-500/15 text-accent-300 shadow-glow" : "text-slate-400 hover:bg-ink-800 hover:text-slate-200"
              }`}
            >
              <span className="text-base">{item.icon}</span>
              {item.label}
            </Link>
          );
        })}
      </nav>

      <div className="border-t border-ink-700 px-4 py-4 text-[11px] text-slate-500">
        <div className="mb-1 font-semibold text-slate-400">The Great Agent Hackathon 2026</div>
        Track 1 — Customer &amp; Employee Experience
      </div>
    </aside>
  );
}
