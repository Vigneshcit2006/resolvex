"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { ApprovalRequest, Ticket } from "@/types";
import { StatusBadge, RiskBadge } from "@/components/StatusBadge";

interface HealthState {
  status: string;
  demo_mode: boolean;
  llm_configured: boolean;
  mock_freshworks: boolean;
}

function Card({ label, value, sub }: { label: string; value: string | number; sub?: string }) {
  return (
    <div className="rounded-xl border border-ink-700 bg-ink-900 p-5">
      <div className="text-xs font-medium uppercase tracking-wide text-slate-500">{label}</div>
      <div className="mt-1 text-2xl font-bold text-white">{value}</div>
      {sub && <div className="mt-1 text-xs text-slate-500">{sub}</div>}
    </div>
  );
}

export default function AdminPage() {
  const [health, setHealth] = useState<HealthState | null>(null);
  const [approvals, setApprovals] = useState<ApprovalRequest[]>([]);
  const [tickets, setTickets] = useState<Ticket[]>([]);

  useEffect(() => {
    const load = () => {
      api.health().then(setHealth).catch(() => setHealth(null));
      api.listApprovals().then(setApprovals).catch(() => {});
      api.listTickets().then(setTickets).catch(() => {});
    };
    load();
    const interval = setInterval(load, 4000);
    return () => clearInterval(interval);
  }, []);

  const pendingApprovals = approvals.filter((a) => a.status === "pending");
  const openTickets = tickets.filter((t) => t.status === "open" || t.status === "in_progress");

  return (
    <div className="mx-auto max-w-5xl px-8 py-8">
      <header className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-lg font-bold text-white">Admin / System View</h1>
          <p className="text-sm text-slate-400">Operational overview of ResolveX's agents, approvals, and tickets.</p>
        </div>
        <div className="flex items-center gap-2">
          <span className={`h-2.5 w-2.5 rounded-full ${health ? "bg-risk-low" : "bg-risk-critical"}`} />
          <span className="text-sm text-slate-400">{health ? "System healthy" : "Backend unreachable"}</span>
        </div>
      </header>

      <div className="mb-8 grid grid-cols-2 gap-4 md:grid-cols-4">
        <Card label="Pending Approvals" value={pendingApprovals.length} sub="Awaiting human decision" />
        <Card label="Open Tickets" value={openTickets.length} sub="Escalated to humans" />
        <Card label="Total Tickets" value={tickets.length} />
        <Card label="Mode" value={health?.demo_mode ? "DEMO" : "LIVE LLM"} sub={health?.mock_freshworks ? "Mock Freshworks" : "Freshworks live"} />
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <section className="rounded-xl border border-ink-700 bg-ink-900 p-5">
          <h2 className="mb-3 text-sm font-semibold text-white">Approvals</h2>
          {approvals.length === 0 ? (
            <p className="text-sm text-slate-500">No approvals recorded yet.</p>
          ) : (
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="text-xs uppercase tracking-wide text-slate-500">
                  <th className="pb-2">Employee</th>
                  <th className="pb-2">Action</th>
                  <th className="pb-2">Risk</th>
                  <th className="pb-2">Status</th>
                </tr>
              </thead>
              <tbody>
                {approvals.slice(0, 8).map((a) => (
                  <tr key={a.id} className="border-t border-ink-800">
                    <td className="py-2 text-slate-300">{a.employee_id}</td>
                    <td className="py-2 capitalize text-slate-300">{a.action.replace(/_/g, " ")}</td>
                    <td className="py-2">
                      <RiskBadge level={a.risk_level} />
                    </td>
                    <td className="py-2">
                      <StatusBadge status={a.status} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </section>

        <section className="rounded-xl border border-ink-700 bg-ink-900 p-5">
          <h2 className="mb-3 text-sm font-semibold text-white">Tickets</h2>
          {tickets.length === 0 ? (
            <p className="text-sm text-slate-500">No tickets created yet.</p>
          ) : (
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="text-xs uppercase tracking-wide text-slate-500">
                  <th className="pb-2">#</th>
                  <th className="pb-2">Title</th>
                  <th className="pb-2">Priority</th>
                  <th className="pb-2">Status</th>
                </tr>
              </thead>
              <tbody>
                {tickets.slice(0, 8).map((t) => (
                  <tr key={t.id} className="border-t border-ink-800">
                    <td className="py-2 text-slate-500">#{t.id}</td>
                    <td className="py-2 max-w-[200px] truncate text-slate-300">{t.title}</td>
                    <td className="py-2 capitalize text-slate-300">{t.priority}</td>
                    <td className="py-2">
                      <StatusBadge status={t.status} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </section>
      </div>
    </div>
  );
}
