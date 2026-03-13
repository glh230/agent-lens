/**
 * API client for AgentLens backend.
 * Reads base URL and API key from environment variables.
 */

import type {
  AgentRun,
  RunList,
  GlobalSummary,
  AgentSummary,
  TimeseriesPoint,
} from "./types";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const API_KEY = process.env.NEXT_PUBLIC_API_KEY ?? "dev-key";

async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      "X-Api-Key": API_KEY,
      ...(init?.headers ?? {}),
    },
    // Disable Next.js caching for live data
    cache: "no-store",
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`API error ${res.status}: ${text}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  /** Global platform metrics */
  getSummary(): Promise<GlobalSummary> {
    return apiFetch<GlobalSummary>("/metrics/summary");
  },

  /** Per-agent metrics list */
  getAgentSummaries(): Promise<AgentSummary[]> {
    return apiFetch<AgentSummary[]>("/metrics/agents");
  },

  /** Time-bucketed metrics for charts */
  getTimeseries(hours = 24, bucketMinutes = 60, agentName?: string): Promise<TimeseriesPoint[]> {
    const params = new URLSearchParams({
      hours: String(hours),
      bucket_minutes: String(bucketMinutes),
    });
    if (agentName) params.set("agent_name", agentName);
    return apiFetch<TimeseriesPoint[]>(`/metrics/timeseries?${params}`);
  },

  /** Paginated run list */
  getRuns(params?: {
    agent_name?: string;
    status?: string;
    page?: number;
    page_size?: number;
  }): Promise<RunList> {
    const qs = new URLSearchParams();
    if (params?.agent_name) qs.set("agent_name", params.agent_name);
    if (params?.status) qs.set("status", params.status);
    if (params?.page) qs.set("page", String(params.page));
    if (params?.page_size) qs.set("page_size", String(params.page_size));
    return apiFetch<RunList>(`/runs?${qs}`);
  },

  /** Single run detail */
  getRun(id: string): Promise<AgentRun> {
    return apiFetch<AgentRun>(`/runs/${id}`);
  },

  /** All agents */
  getAgents(): Promise<{ agent_name: string; total_runs: number }[]> {
    return apiFetch("/agents");
  },
};
