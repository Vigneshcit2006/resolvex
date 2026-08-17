"use client";

import { useEffect, useState } from "react";
import { api, ApiError } from "@/lib/api";
import { publishRequestId } from "@/lib/requestBus";
import type { ChatResponse, Employee } from "@/types";
import { StatusBadge } from "@/components/StatusBadge";
import { AgentFlowDiagram } from "@/components/AgentFlowDiagram";

interface ChatTurn {
  role: "employee" | "assistant";
  text: string;
  timestamp: string;
  response?: ChatResponse;
}

const QUICK_PROMPTS = [
  "My VPN isn't working and I can't access payroll.",
  "Give me administrator access.",
  "What is the policy on VPN renewal?",
];

export default function ChatPage() {
  const [employees, setEmployees] = useState<Employee[]>([]);
  const [employeeId, setEmployeeId] = useState("EMP001");
  const [message, setMessage] = useState("");
  const [turns, setTurns] = useState<ChatTurn[]>([]);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .listEmployees()
      .then(setEmployees)
      .catch(() => setError("Could not reach the ResolveX backend. Make sure it's running on port 8000."));
  }, []);

  const send = async (text: string) => {
    if (!text.trim() || sending) return;
    setError(null);
    setSending(true);
    const now = new Date().toISOString();
    setTurns((prev) => [...prev, { role: "employee", text, timestamp: now }]);
    setMessage("");

    try {
      const response = await api.chat(employeeId, text);
      publishRequestId(response.request_id);
      setTurns((prev) => [
        ...prev,
        { role: "assistant", text: response.response, timestamp: new Date().toISOString(), response },
      ]);
    } catch (e) {
      const msg = e instanceof ApiError ? e.message : "Something went wrong processing your request.";
      setError(msg);
    } finally {
      setSending(false);
    }
  };

  const currentEmployee = employees.find((e) => e.employee_id === employeeId);

  return (
    <div className="mx-auto flex h-screen max-w-4xl flex-col">
      <header className="border-b border-ink-700 px-8 py-5">
        <h1 className="text-lg font-bold text-white">Employee Chat</h1>
        <p className="text-sm text-slate-400">Describe your issue in plain language — ResolveX will investigate and resolve it.</p>

        <div className="mt-4 flex items-center gap-3">
          <label className="text-xs font-medium text-slate-500">Employee</label>
          <select
            value={employeeId}
            onChange={(e) => setEmployeeId(e.target.value)}
            className="rounded-lg border border-ink-700 bg-ink-900 px-3 py-1.5 text-sm text-slate-200 focus:border-accent-500 focus:outline-none"
          >
            {employees.map((emp) => (
              <option key={emp.employee_id} value={emp.employee_id}>
                {emp.employee_id} — {emp.name} ({emp.department})
              </option>
            ))}
          </select>
          {currentEmployee && (
            <span className="text-xs text-slate-500">{currentEmployee.role}, reports to {currentEmployee.manager}</span>
          )}
        </div>
      </header>

      <div className="flex-1 space-y-6 overflow-y-auto px-8 py-6">
        {turns.length === 0 && (
          <div className="rounded-xl border border-dashed border-ink-700 p-8 text-center">
            <p className="text-sm text-slate-400">Try one of the demo scenarios:</p>
            <div className="mt-3 flex flex-wrap justify-center gap-2">
              {QUICK_PROMPTS.map((p) => (
                <button
                  key={p}
                  onClick={() => send(p)}
                  className="rounded-full border border-ink-600 bg-ink-900 px-4 py-1.5 text-xs font-medium text-slate-300 transition hover:border-accent-500 hover:text-accent-300"
                >
                  {p}
                </button>
              ))}
            </div>
          </div>
        )}

        {turns.map((turn, idx) => (
          <div key={idx} className={`flex ${turn.role === "employee" ? "justify-end" : "justify-start"}`}>
            <div className={`max-w-2xl ${turn.role === "employee" ? "" : "w-full"}`}>
              <div
                className={`rounded-2xl px-4 py-3 text-sm whitespace-pre-wrap ${
                  turn.role === "employee" ? "bg-accent-500 text-white" : "border border-ink-700 bg-ink-900 text-slate-200"
                }`}
              >
                {turn.text}
              </div>
              <div className={`mt-1 text-[11px] text-slate-600 ${turn.role === "employee" ? "text-right" : ""}`}>
                {new Date(turn.timestamp).toLocaleTimeString()}
              </div>

              {turn.response && (
                <div className="mt-3 space-y-3">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="text-xs text-slate-500">Final status:</span>
                    <StatusBadge status={turn.response.status} />
                    <span className="text-xs text-slate-600">
                      · {turn.response.metrics.total_actions} action(s) · {turn.response.metrics.human_interventions} approval(s) ·{" "}
                      {turn.response.metrics.duration_seconds}s
                    </span>
                  </div>
                  <AgentFlowDiagram plan={turn.response.plan} results={turn.response.results} />
                  {turn.response.approvals.length > 0 && (
                    <div className="rounded-lg border border-risk-medium/30 bg-risk-medium/5 px-4 py-2 text-xs text-risk-medium">
                      ⚠ {turn.response.approvals.length} action(s) require human approval — see the Approval Center.
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>
        ))}

        {sending && <div className="text-sm text-slate-500">ResolveX is investigating…</div>}
        {error && <div className="rounded-lg border border-risk-critical/30 bg-risk-critical/5 px-4 py-2 text-sm text-risk-critical">{error}</div>}
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          send(message);
        }}
        className="border-t border-ink-700 px-8 py-4"
      >
        <div className="flex gap-3">
          <input
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            placeholder="Describe your issue…"
            className="flex-1 rounded-xl border border-ink-700 bg-ink-900 px-4 py-3 text-sm text-slate-200 placeholder:text-slate-600 focus:border-accent-500 focus:outline-none"
          />
          <button
            type="submit"
            disabled={sending}
            className="rounded-xl bg-accent-500 px-6 py-3 text-sm font-semibold text-white transition hover:bg-accent-400 disabled:opacity-50"
          >
            Send
          </button>
        </div>
      </form>
    </div>
  );
}
