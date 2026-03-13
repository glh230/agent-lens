/**
 * /agents page — list all agents with metrics.
 */

import { api } from "@/lib/api";

export default async function AgentsPage() {
  let agents = null;
  let error = null;
  try {
    agents = await api.getAgentSummaries();
  } catch (err) {
    error = String(err);
  }

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Agents</h1>
        {agents && (
          <p className="text-gray-500 text-sm mt-1">
            {agents.length} active agent{agents.length !== 1 ? "s" : ""}
          </p>
        )}
      </div>

      {error && (
        <div className="bg-red-900/20 border border-red-800 text-red-400 rounded-lg p-4 text-sm">
          {error}
        </div>
      )}

      {agents && agents.length === 0 && (
        <div className="text-center py-12 text-gray-500">
          No agents yet. Start logging runs via <code className="bg-gray-800 px-1 rounded">POST /runs</code>.
        </div>
      )}

      {agents && agents.length > 0 && (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {agents.map((a) => (
            <div
              key={a.agent_name}
              className="bg-gray-900 rounded-xl border border-gray-800 p-5 flex flex-col gap-3 hover:border-blue-500/50 transition-colors"
            >
              <div className="flex items-center gap-2">
                <span className="text-lg">🤖</span>
                <span className="font-mono text-blue-300 font-semibold">{a.agent_name}</span>
              </div>
              <div className="grid grid-cols-2 gap-2 text-sm">
                <div className="text-gray-400">Total runs</div>
                <div className="text-white font-medium">{a.total_runs.toLocaleString()}</div>
                <div className="text-gray-400">Error rate</div>
                <div className={a.error_rate > 0.1 ? "text-red-400 font-medium" : "text-green-400 font-medium"}>
                  {(a.error_rate * 100).toFixed(1)}%
                </div>
                <div className="text-gray-400">Total cost</div>
                <div className="text-green-300 font-mono text-xs">${a.total_cost_usd.toFixed(5)}</div>
                <div className="text-gray-400">Avg latency</div>
                <div className="text-white">{a.avg_latency_ms ? `${a.avg_latency_ms.toFixed(0)}ms` : "—"}</div>
                <div className="text-gray-400">P95 latency</div>
                <div className="text-white">{a.p95_latency_ms ? `${a.p95_latency_ms.toFixed(0)}ms` : "—"}</div>
                <div className="text-gray-400">Tokens used</div>
                <div className="text-white">{a.total_tokens.toLocaleString()}</div>
              </div>
              {a.last_run && (
                <div className="text-xs text-gray-600 mt-1">
                  Last run: {new Date(a.last_run).toLocaleString()}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
