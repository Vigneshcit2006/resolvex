"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { getLastRequestId, onNewRequest } from "@/lib/requestBus";
import type { AgentEvent, RequestState } from "@/types";
import { EventTimeline } from "@/components/EventTimeline";
import { StatusBadge } from "@/components/StatusBadge";

export default function ActivityPage() {
  const [requestId, setRequestId] = useState<string | null>(null);
  const [events, setEvents] = useState<AgentEvent[]>([]);
  const [requestState, setRequestState] = useState<RequestState | null>(null);

  useEffect(() => {
    setRequestId(getLastRequestId());
    const unsubscribe = onNewRequest((id) => {
      setRequestId(id);
      setEvents([]);
    });
    return unsubscribe;
  }, []);

  useEffect(() => {
    if (!requestId) return;

    let cancelled = false;
    const poll = async () => {
      try {
        const [fetchedEvents, state] = await Promise.all([
          api.getRequestEvents(requestId) as Promise<AgentEvent[]>,
          api.getRequest(requestId),
        ]);
        if (!cancelled) {
          setEvents(fetchedEvents);
          setRequestState(state);
        }
      } catch {
        // request may not exist yet if events haven't been fetched — ignore transient errors
      }
    };

    poll();
    const interval = setInterval(poll, 1500);
    return () => {
      cancelled = true;
      clearInterval(interval);
    };
  }, [requestId]);

  return (
    <div className="mx-auto max-w-3xl px-8 py-8">
      <header className="mb-6">
        <h1 className="text-lg font-bold text-white">Live Agent Activity</h1>
        <p className="text-sm text-slate-400">Watch the orchestrator, specialist agents, and verification agent work in real time.</p>
      </header>

      {!requestId && (
        <div className="rounded-xl border border-dashed border-ink-700 p-10 text-center text-sm text-slate-500">
          No active request. Send a message from the Employee Chat page to see live agent activity here.
        </div>
      )}

      {requestId && (
        <>
          <div className="mb-4 flex items-center justify-between rounded-xl border border-ink-700 bg-ink-900 px-4 py-3">
            <div className="text-xs text-slate-500">
              Request <span className="font-mono text-slate-300">{requestId}</span>
            </div>
            {requestState && <StatusBadge status={requestState.status} />}
          </div>
          <div className="rounded-xl border border-ink-700 bg-ink-950 p-2">
            <EventTimeline events={events} live={requestState?.status === "in_progress"} />
          </div>
        </>
      )}
    </div>
  );
}
