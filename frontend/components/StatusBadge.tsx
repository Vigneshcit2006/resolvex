import type { RiskLevel } from "@/types";

const RISK_STYLES: Record<RiskLevel, string> = {
  LOW: "bg-risk-low/15 text-risk-low border-risk-low/30",
  MEDIUM: "bg-risk-medium/15 text-risk-medium border-risk-medium/30",
  HIGH: "bg-risk-high/15 text-risk-high border-risk-high/30",
  CRITICAL: "bg-risk-critical/15 text-risk-critical border-risk-critical/30",
};

export function RiskBadge({ level }: { level: RiskLevel | string }) {
  const style = RISK_STYLES[level as RiskLevel] || "bg-ink-600/30 text-slate-300 border-ink-600";
  return (
    <span className={`inline-flex items-center rounded-md border px-2 py-0.5 text-xs font-semibold tracking-wide ${style}`}>
      {level}
    </span>
  );
}

const STATUS_STYLES: Record<string, string> = {
  resolved: "bg-risk-low/15 text-risk-low border-risk-low/30",
  pending_approval: "bg-risk-medium/15 text-risk-medium border-risk-medium/30",
  pending: "bg-risk-medium/15 text-risk-medium border-risk-medium/30",
  approved: "bg-risk-low/15 text-risk-low border-risk-low/30",
  rejected: "bg-risk-critical/15 text-risk-critical border-risk-critical/30",
  escalated: "bg-risk-high/15 text-risk-high border-risk-high/30",
  failed: "bg-risk-critical/15 text-risk-critical border-risk-critical/30",
  partially_resolved: "bg-risk-high/15 text-risk-high border-risk-high/30",
  open: "bg-accent-500/15 text-accent-300 border-accent-500/30",
  in_progress: "bg-risk-medium/15 text-risk-medium border-risk-medium/30",
  closed: "bg-slate-500/15 text-slate-300 border-slate-500/30",
};

export function StatusBadge({ status }: { status: string }) {
  const style = STATUS_STYLES[status] || "bg-ink-600/30 text-slate-300 border-ink-600";
  const label = status.replace(/_/g, " ");
  return (
    <span className={`inline-flex items-center rounded-md border px-2 py-0.5 text-xs font-semibold capitalize tracking-wide ${style}`}>
      {label}
    </span>
  );
}
