/**
 * Main dashboard page.
 * Server component — data fetched at render time.
 */

import { api } from "@/lib/api";
import { StatCard } from "@/components/StatCard";
import { RunsTable } from "@/components/RunsTable";
import { MetricsChart, AgentBarChart } from "@/components/MetricsChart";

export const revalidate = 30; // Revalidate every 30s

async function getData() {
  try {
    const [summary, agents, timeseries, runs] = await Promise.all([
      api.getSummary(),
      api.getAgentSummaries(),
      api.getTimeseries(24, 60),
      api.getRuns({ page_size: 20 }),
    ]);
    return { summary, agents, timeseries, runs, error: null };
  } catch (err) {
    console.error("Dashboard data fetch failed:", err);
    return { summary: null, agents: [], timeseries: [], runs: null, error: String(err) };
  }
}

export default async function DashboardPage() {
  const { summary, agents, timeseries, runs, error } = await getData();

  if (error || !summary) {
    return (
      <div className="flex flex-col items-center justify-center py-24 gap-4">
        <div className="text-4xl">🔌</div>
        <h2 className="text-xl font-semibold text-gray-300">Backend not connected</h2>
        <p className="text-gray-500 text-sm max-w-md text-center">
          Make sure the AgentLens backend is running on{" "}
          <code className="bg-gray-800 px-1 rounded">
            {process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"}
          </code>
          .
        </p>
        {error && (
          <pre className="bg-gray-900 border border-red-800 text-red-400 text-xs rounded-lg p-4 max-w-xl overflow-x-auto">
            {error}
          </pre>
        )}
      </div>
    );
  }

  const agentBarData = agents.slice(0, 8).map((a) => ({
    agent_name: a.agent_name,
    total_cost_usd: a.total_cost_usd,
    total_runs: a.total_runs,
  }));

  return (
    <div className="flex flex-col gap-8">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-white">Overview</h1>
        <p className="text-gray-500 text-sm mt-1">Last 24 hours · Auto-refreshes every 30s</p>
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <StatCard
          icon="🚀"
          label="Total Runs"
          value={summary.total_runs.toLocaleString()}
          sub={`${summary.runs_today} today`}
          color="blue"
        />
        <StatCard
          icon="💸"
          label="Total Cost"
          value={`$${summary.total_cost_usd.toFixed(4)}`}
          sub={`$${summary.cost_today.toFixed(4)} today`}
          color="green"
        />
        <StatCard
          icon="⚡"
          label="Avg Latency"
          value={summary.avg_latency_ms ? `${summary.avg_latency_ms.toFixed(0)}ms` : "—"}
          color="yellow"
        />
        <StatCard
          icon="🚨"
          label="Error Rate"
          value={`${(summary.error_rate * 100).toFixed(1)}%`}
          sub={`${summary.active_agents} active agents`}
          color={summary.error_rate > 0.1 ? "red" : "default"}
        />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <MetricsChart data={timeseries} metric="runs" title="Runs / hour (24h)" />
        <MetricsChart data={timeseries} metric="cost_usd" title="Cost USD / hour (24h)" />
        <MetricsChart data={timeseries} metric="latency" title="Avg Latency ms / hour (24h)" />
      </div>

      {/* Agent cost bar chart */}
      {agentBarData.length > 0 && (
        <AgentBarChart data={agentBarData} />
      )}

      {/* Agents table */}
      {agents.length > 0 && (
        <div>
          <h2 className="text-lg font-semibold text-white mb-3">Agents</h2>
          <div className="overflow-x-auto rounded-xl border border-gray-800">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-gray-900 text-gray-400 text-left">
                  <th className="px-4 py-3">Agent</th>
                  <th className="px-4 py-3">Runs</th>
                  <th className="px-4 py-3">Errors</th>
                  <th className="px-4 py-3">Error Rate</th>
                  <th className="px-4 py-3">Total Cost</th>
                  <th className="px-4 py-3">Avg Latency</th>
                  <th className="px-4 py-3">P95 Latency</th>
                  <th className="px-4 py-3">Tokens</th>
                </tr>
              </thead>
              <tbody>
                {agents.map((a, i) => (
                  <tr
                    key={a.agent_name}
                    className={`border-t border-gray-800 ${i % 2 === 0 ? "bg-gray-950" : "bg-gray-900/50"}`}
                  >
                    <td className="px-4 py-3 font-mono text-blue-300">{a.agent_name}</td>
                    <td className="px-4 py-3">{a.total_runs}</td>
                    <td className="px-4 py-3 text-red-400">{a.error_runs}</td>
                    <td className="px-4 py-3">
                      <span className={a.error_rate > 0.1 ? "text-red-400" : "text-gray-400"}>
                        {(a.error_rate * 100).toFixed(1)}%
                      </span>
                    </td>
                    <td className="px-4 py-3 font-mono text-green-300 text-xs">
                      ${a.total_cost_usd.toFixed(5)}
                    </td>
                    <td className="px-4 py-3 text-gray-300">
                      {a.avg_latency_ms ? `${a.avg_latency_ms.toFixed(0)}ms` : "—"}
                    </td>
                    <td className="px-4 py-3 text-gray-300">
                      {a.p95_latency_ms ? `${a.p95_latency_ms.toFixed(0)}ms` : "—"}
                    </td>
                    <td className="px-4 py-3 text-gray-400">{a.total_tokens.toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Recent runs */}
      <div>
        <h2 className="text-lg font-semibold text-white mb-3">Recent Runs</h2>
        <RunsTable runs={runs?.items ?? []} />
      </div>
    </div>
  );
}
