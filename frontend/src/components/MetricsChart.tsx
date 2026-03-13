"use client";

import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  BarChart,
  Bar,
  Legend,
} from "recharts";
import type { TimeseriesPoint } from "@/lib/types";
import { format, parseISO } from "date-fns";

interface MetricsChartProps {
  data: TimeseriesPoint[];
  metric: "runs" | "cost_usd" | "latency";
  title: string;
}

export function MetricsChart({ data, metric, title }: MetricsChartProps) {
  const formatted = data.map((d) => ({
    ...d,
    time: format(parseISO(d.bucket), "HH:mm"),
    latency: d.avg_latency_ms ?? 0,
  }));

  const color =
    metric === "cost_usd" ? "#34d399" : metric === "runs" ? "#60a5fa" : "#f59e0b";

  return (
    <div className="bg-gray-900 rounded-xl p-5 border border-gray-800">
      <h3 className="text-sm font-semibold text-gray-300 mb-4">{title}</h3>
      <ResponsiveContainer width="100%" height={200}>
        <AreaChart data={formatted}>
          <defs>
            <linearGradient id={`grad-${metric}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor={color} stopOpacity={0.3} />
              <stop offset="95%" stopColor={color} stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
          <XAxis dataKey="time" tick={{ fill: "#6b7280", fontSize: 11 }} />
          <YAxis tick={{ fill: "#6b7280", fontSize: 11 }} />
          <Tooltip
            contentStyle={{ background: "#111827", border: "1px solid #374151", borderRadius: "8px" }}
            labelStyle={{ color: "#9ca3af" }}
            itemStyle={{ color: color }}
          />
          <Area
            type="monotone"
            dataKey={metric === "latency" ? "latency" : metric}
            stroke={color}
            fill={`url(#grad-${metric})`}
            strokeWidth={2}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}

interface AgentBarChartProps {
  data: { agent_name: string; total_cost_usd: number; total_runs: number }[];
}

export function AgentBarChart({ data }: AgentBarChartProps) {
  return (
    <div className="bg-gray-900 rounded-xl p-5 border border-gray-800">
      <h3 className="text-sm font-semibold text-gray-300 mb-4">Cost by Agent</h3>
      <ResponsiveContainer width="100%" height={200}>
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
          <XAxis dataKey="agent_name" tick={{ fill: "#6b7280", fontSize: 10 }} />
          <YAxis tick={{ fill: "#6b7280", fontSize: 11 }} />
          <Tooltip
            contentStyle={{ background: "#111827", border: "1px solid #374151", borderRadius: "8px" }}
            labelStyle={{ color: "#9ca3af" }}
          />
          <Legend wrapperStyle={{ color: "#9ca3af", fontSize: 12 }} />
          <Bar dataKey="total_cost_usd" name="Cost (USD)" fill="#34d399" radius={[4, 4, 0, 0]} />
          <Bar dataKey="total_runs" name="Runs" fill="#60a5fa" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
