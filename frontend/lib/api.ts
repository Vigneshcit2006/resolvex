import type { ApprovalRequest, ChatResponse, Employee, RequestState, Ticket } from "@/types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_BASE}${path}`, {
      ...init,
      headers: { "Content-Type": "application/json", ...(init?.headers || {}) },
      cache: "no-store",
    });
  } catch {
    throw new ApiError("Could not reach the ResolveX backend. Is it running on port 8000?", 0);
  }
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      detail = body.detail || detail;
    } catch {
      // ignore parse failure
    }
    throw new ApiError(detail, res.status);
  }
  return res.json() as Promise<T>;
}

export const api = {
  health: () => request<{ status: string; demo_mode: boolean; llm_configured: boolean; mock_freshworks: boolean }>("/api/health"),
  listEmployees: () => request<Employee[]>("/api/employees"),
  getEmployee: (id: string) => request<Employee>(`/api/employees/${id}`),
  chat: (employee_id: string, message: string) =>
    request<ChatResponse>("/api/chat", { method: "POST", body: JSON.stringify({ employee_id, message }) }),
  getRequest: (requestId: string) => request<RequestState>(`/api/requests/${requestId}`),
  getRequestEvents: (requestId: string) => request(`/api/requests/${requestId}/events`),
  listApprovals: () => request<ApprovalRequest[]>("/api/approvals"),
  approve: (id: number) => request<ApprovalRequest>(`/api/approvals/${id}/approve`, { method: "POST" }),
  reject: (id: number) => request<ApprovalRequest>(`/api/approvals/${id}/reject`, { method: "POST" }),
  listTickets: () => request<Ticket[]>("/api/tickets"),
};

export { ApiError };
