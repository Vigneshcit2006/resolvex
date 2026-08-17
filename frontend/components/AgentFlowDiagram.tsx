"use client";

import type { PlanStep, IssueResult } from "@/types";

const AGENT_LABELS: Record<string, string> = {
  employee: "Employee",
  orchestrator: "Orchestrator",
  it_agent: "IT Agent",
  access_agent: "Access Agent",
  knowledge_agent: "Knowledge Agent",
  verification_agent: "Verification",
};

const AGENT_COLORS: Record<string, string> = {
  orchestrator: "border-accent-500 text-accent-300 bg-accent-500/10",
  it_agent: "border-sky-500 text-sky-300 bg-sky-500/10",
  access_agent: "border-purple-500 text-purple-300 bg-purple-500/10",
  knowledge_agent: "border-teal-500 text-teal-300 bg-teal-500/10",
  verification_agent: "border-emerald-500 text-emerald-300 bg-emerald-500/10",
};

function Node({ agent }: { agent: string }) {
  return (
    <div className={`rounded-lg border px-3 py-1.5 text-xs font-semibold ${AGENT_COLORS[agent] || "border-ink-600 text-slate-300 bg-ink-800"}`}>
      {AGENT_LABELS[agent] || agent}
    </div>
  );
}

function Arrow() {
  return <div className="text-slate-600">→</div>;
}

/** Visual multi-agent workflow: Employee -> Orchestrator -> specialist(s) -> MCP -> Verification. */
export function AgentFlowDiagram({ plan, results }: { plan: PlanStep[]; results: IssueResult[] }) {
  if (plan.length === 0) return null;

  return (
    <div className="space-y-4 rounded-xl border border-ink-700 bg-ink-900 p-4">
      <div className="flex items-center gap-2">
        <Node agent="employee" />
        <Arrow />
        <Node agent="orchestrator" />
      </div>
      <div className="space-y-3 pl-6">
        {plan.map((step) => {
          const result = results.find((r) => r.issue === step.issue);
          const needsApproval = result?.status === "pending_approval";
          return (
            <div key={step.step} className="flex flex-wrap items-center gap-2 border-l-2 border-ink-700 pl-4">
              <Node agent={step.agent} />
              <Arrow />
              <div className="rounded-lg border border-ink-600 bg-ink-800 px-3 py-1.5 text-xs font-medium text-slate-300">
                MCP: {step.issue}
              </div>
              {needsApproval && (
                <>
                  <Arrow />
                  <div className="rounded-lg border border-risk-medium/40 bg-risk-medium/10 px-3 py-1.5 text-xs font-semibold text-risk-medium">
                    Approval
                  </div>
                </>
              )}
              <Arrow />
              <Node agent="verification_agent" />
            </div>
          );
        })}
      </div>
    </div>
  );
}
