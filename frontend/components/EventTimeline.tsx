"use client";

import type { AgentEvent } from "@/types";

const STATUS_ICON: Record<string, string> = {
  success: "✓",
  info: "•",
  warning: "⚠",
  error: "✗",
};

const STATUS_COLOR: Record<string, string> = {
  success: "text-risk-low",
  info: "text-accent-400",
  warning: "text-risk-medium",
  error: "text-risk-critical",
};

const AGENT_LABELS: Record<string, string> = {
  orchestrator: "Orchestrator",
  it_agent: "IT Agent",
  access_agent: "Access Agent",
  knowledge_agent: "Knowledge Agent",
  verification_agent: "Verification Agent",
};

export function EventTimeline({ events, live }: { events: AgentEvent[]; live?: boolean }) {
  if (events.length === 0) {
    return <div className="rounded-xl border border-dashed border-ink-700 p-8 text-center text-sm text-slate-500">No agent activity yet. Send a request from the Employee Chat page to see it appear here.</div>;
  }

  return (
    <div className="space-y-1">
      {events.map((event, idx) => {
        const isLatest = live && idx === events.length - 1;
        return (
          <div
            key={event.id}
            className="animate-fade-slide-in flex items-start gap-3 rounded-lg border border-transparent px-3 py-2 hover:border-ink-700 hover:bg-ink-900"
          >
            <span className={`mt-0.5 w-4 shrink-0 text-center font-bold ${STATUS_COLOR[event.status]} ${isLatest ? "pulse-dot" : ""}`}>
              {STATUS_ICON[event.status] || "•"}
            </span>
            <div className="min-w-0 flex-1">
              <div className="flex flex-wrap items-baseline gap-2">
                <span className="text-xs font-semibold uppercase tracking-wide text-slate-400">
                  {AGENT_LABELS[event.agent] || event.agent}
                </span>
                <span className="text-[11px] text-slate-600">{new Date(event.timestamp).toLocaleTimeString()}</span>
              </div>
              <div className="text-sm text-slate-200">{event.message}</div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
