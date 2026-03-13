export interface AgentRun {
  id: string;
  agent_name: string;
  provider: string;
  model: string;
  status: "success" | "error" | "timeout";
  prompt_tokens: number;
  completion_tokens: number;
  total_tokens: number;
  latency_ms: number | null;
  cost_usd: number;
  error_message: string | null;
  prompt_preview: string | null;
  response_preview: string | null;
  metadata: Record<string, unknown>;
  created_at: string;
}

export interface RunList {
  items: AgentRun[];
  total: number;
  page: number;
  page_size: number;
}

export interface GlobalSummary {
  total_runs: number;
  total_cost_usd: number;
  total_tokens: number;
  avg_latency_ms: number | null;
  error_rate: number;
  active_agents: number;
  runs_today: number;
  cost_today: number;
}

export interface AgentSummary {
  agent_name: string;
  total_runs: number;
  success_runs: number;
  error_runs: number;
  error_rate: number;
  total_cost_usd: number;
  avg_latency_ms: number | null;
  p95_latency_ms: number | null;
  total_tokens: number;
  last_run: string | null;
}

export interface TimeseriesPoint {
  bucket: string;
  runs: number;
  cost_usd: number;
  avg_latency_ms: number | null;
  error_rate: number;
}
