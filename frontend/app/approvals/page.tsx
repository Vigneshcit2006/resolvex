"use client";

import { useEffect, useState, useCallback } from "react";
import { api } from "@/lib/api";
import type { ApprovalRequest } from "@/types";
import { ApprovalCard } from "@/components/ApprovalCard";

export default function ApprovalsPage() {
  const [approvals, setApprovals] = useState<ApprovalRequest[]>([]);
  const [loading, setLoading] = useState(true);

  const refresh = useCallback(async () => {
    try {
      const data = await api.listApprovals();
      setApprovals(data);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refresh();
    const interval = setInterval(refresh, 3000);
    return () => clearInterval(interval);
  }, [refresh]);

  const decide = async (id: number, decision: "approve" | "reject") => {
    if (decision === "approve") await api.approve(id);
    else await api.reject(id);
    await refresh();
  };

  const pending = approvals.filter((a) => a.status === "pending");
  const resolved = approvals.filter((a) => a.status !== "pending");

  return (
    <div className="mx-auto max-w-3xl px-8 py-8">
      <header className="mb-6">
        <h1 className="text-lg font-bold text-white">Approval Center</h1>
        <p className="text-sm text-slate-400">HIGH and CRITICAL risk actions pause here until a human decides.</p>
      </header>

      {loading ? (
        <div className="text-sm text-slate-500">Loading…</div>
      ) : (
        <div className="space-y-8">
          <section>
            <h2 className="mb-3 text-xs font-semibold uppercase tracking-wide text-slate-500">
              Pending ({pending.length})
            </h2>
            {pending.length === 0 ? (
              <div className="rounded-xl border border-dashed border-ink-700 p-6 text-center text-sm text-slate-500">
                No approvals waiting on you right now.
              </div>
            ) : (
              <div className="space-y-4">
                {pending.map((a) => (
                  <ApprovalCard key={a.id} approval={a} onDecide={decide} />
                ))}
              </div>
            )}
          </section>

          {resolved.length > 0 && (
            <section>
              <h2 className="mb-3 text-xs font-semibold uppercase tracking-wide text-slate-500">History</h2>
              <div className="space-y-4">
                {resolved.map((a) => (
                  <ApprovalCard key={a.id} approval={a} onDecide={decide} />
                ))}
              </div>
            </section>
          )}
        </div>
      )}
    </div>
  );
}
