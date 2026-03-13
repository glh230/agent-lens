"use client";

import type { AgentRun } from "@/lib/types";

interface RunsTableProps {
  runs: AgentRun[];
}

const statusBadge = (status: string) => {
  const base = "inline-block px-2 py-0.5 rounded text-xs font-semibold";
  if (status === "success") return <span className={`${base} bg-green-900 text-green-300`}>success</span>;
  if (status === "error")   return <span className={`${base} bg-red-900 text-red-300`}>error</span>;
  return <span className={`${base} bg-yellow-900 text-yellow-300`}>{status}</span>;
};

export function RunsTable({ runs }: RunsTableProps) {
  if (!runs.length) {
    return (
      <div className="text-center py-12 text-gray-500">
        No runs yet — start logging via <code className="bg-gray-800 px-1 rounded">POST /runs</code>
      </div>
    );
  }

  return (
    <div className="overflow-x-auto rounded-xl border border-gray-800">
      <table className="w-full text-sm">
        <thead>
          <tr className="bg-gray-900 text-gray-400 text-left">
            <th className="px-4 py-3 font-medium">Agent</th>
            <th className="px-4 py-3 font-medium">Model</th>
            <th className="px-4 py-3 font-medium">Status</th>
            <th className="px-4 py-3 font-medium">Tokens</th>
            <th className="px-4 py-3 font-medium">Latency</th>
            <th className="px-4 py-3 font-medium">Cost</th>
            <th className="px-4 py-3 font-medium">Time</th>
          </tr>
        </thead>
        <tbody>
          {runs.map((run, i) => (
            <tr
              key={run.id}
              className={`border-t border-gray-800 hover:bg-gray-800/50 transition-colors ${
                i % 2 === 0 ? "bg-gray-950" : "bg-gray-900/50"
              }`}
            >
              <td className="px-4 py-3 font-mono text-blue-300">{run.agent_name}</td>
              <td className="px-4 py-3 text-gray-300">
                <span className="text-xs text-gray-500">{run.provider}/</span>
                {run.model}
              </td>
              <td className="px-4 py-3">{statusBadge(run.status)}</td>
              <td className="px-4 py-3 text-gray-300">{run.total_tokens.toLocaleString()}</td>
              <td className="px-4 py-3 text-gray-300">
                {run.latency_ms !== null ? `${run.latency_ms.toFixed(0)}ms` : "—"}
              </td>
              <td className="px-4 py-3 text-green-300 font-mono text-xs">
                ${run.cost_usd.toFixed(5)}
              </td>
              <td className="px-4 py-3 text-gray-500 text-xs">
                {new Date(run.created_at).toLocaleString()}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
