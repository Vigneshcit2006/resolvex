"use client";

import { useState } from "react";
import type { ApprovalRequest } from "@/types";
import { RiskBadge, StatusBadge } from "@/components/StatusBadge";

export function ApprovalCard({
  approval,
  onDecide,
}: {
  approval: ApprovalRequest;
  onDecide: (id: number, decision: "approve" | "reject") => Promise<void>;
}) {
  const [busy, setBusy] = useState<"approve" | "reject" | null>(null);

  const decide = async (decision: "approve" | "reject") => {
    setBusy(decision);
    try {
      await onDecide(approval.id, decision);
    } finally {
      setBusy(null);
    }
  };

  const pending = approval.status === "pending";

  return (
    <div
      className={`rounded-xl border p-5 shadow-sm ${
        approval.risk_level === "CRITICAL" ? "border-risk-critical/40 bg-risk-critical/5" : "border-ink-700 bg-ink-900"
      }`}
    >
      <div className="flex items-start justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-sm font-bold text-white">Approval Required</span>
            <RiskBadge level={approval.risk_level} />
            <StatusBadge status={approval.status} />
          </div>
          <div className="mt-3 grid grid-cols-2 gap-x-8 gap-y-1.5 text-sm">
            <div>
              <span className="text-slate-500">Employee</span>
              <div className="font-medium text-slate-200">{approval.employee_id}</div>
            </div>
            <div>
              <span className="text-slate-500">Action</span>
              <div className="font-medium capitalize text-slate-200">{approval.action.replace(/_/g, " ")}</div>
            </div>
          </div>
          <div className="mt-3 text-sm">
            <span className="text-slate-500">Reason / Evidence</span>
            <p className="mt-1 text-slate-300">{approval.reason}</p>
          </div>
          <div className="mt-2 text-[11px] text-slate-600">
            Requested {new Date(approval.created_at).toLocaleString()}
            {approval.resolved_at && <> · Resolved {new Date(approval.resolved_at).toLocaleString()}</>}
          </div>
        </div>
      </div>

      {pending && (
        <div className="mt-4 flex gap-3">
          <button
            onClick={() => decide("approve")}
            disabled={busy !== null}
            className="flex-1 rounded-lg bg-risk-low/90 px-4 py-2 text-sm font-semibold text-ink-950 transition hover:bg-risk-low disabled:opacity-50"
          >
            {busy === "approve" ? "Approving…" : "APPROVE"}
          </button>
          <button
            onClick={() => decide("reject")}
            disabled={busy !== null}
            className="flex-1 rounded-lg border border-risk-critical/50 bg-transparent px-4 py-2 text-sm font-semibold text-risk-critical transition hover:bg-risk-critical/10 disabled:opacity-50"
          >
            {busy === "reject" ? "Rejecting…" : "REJECT"}
          </button>
        </div>
      )}
    </div>
  );
}
