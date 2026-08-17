export type RiskLevel = "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";

export type EventStatus = "info" | "success" | "warning" | "error";

export interface Employee {
  employee_id: string;
  name: string;
  email: string;
  department: string;
  role: string;
  manager: string;
  status: string;
}

export interface PlanStep {
  step: number;
  agent: string;
  issue: string;
  status: string;
}

export interface AgentEvent {
  id: number;
  request_id: string;
  agent: string;
  event_type: string;
  message: string;
  status: EventStatus;
  timestamp: string;
}

export interface ApprovalRequest {
  id: number;
  employee_id: string;
  action: string;
  reason: string;
  risk_level: RiskLevel;
  status: "pending" | "approved" | "rejected";
  request_id: string;
  created_at: string;
  resolved_at: string | null;
}

export interface IssueResult {
  issue: string;
  agent: string;
  status: "resolved" | "pending_approval" | "escalated" | "failed";
  detail: string;
  verified: boolean;
}

export interface ChatMetrics {
  duration_seconds: number;
  human_interventions: number;
  total_actions: number;
  issues_detected: number;
}

export interface ChatResponse {
  request_id: string;
  response: string;
  status: string;
  plan: PlanStep[];
  events: AgentEvent[];
  approvals: ApprovalRequest[];
  results: IssueResult[];
  metrics: ChatMetrics;
}

export interface Ticket {
  id: number;
  employee_id: string;
  title: string;
  description: string;
  status: string;
  priority: string;
  created_at: string;
  updated_at: string;
}

export interface RequestState {
  request_id: string;
  status: string;
  plan: PlanStep[];
  results: IssueResult[];
  metrics: ChatMetrics;
}
