"use client";

interface StatCardProps {
  label: string;
  value: string | number;
  sub?: string;
  icon?: string;
  color?: "default" | "green" | "red" | "yellow" | "blue";
}

const colorMap = {
  default: "border-gray-700",
  green:   "border-green-500/50",
  red:     "border-red-500/50",
  yellow:  "border-yellow-500/50",
  blue:    "border-blue-500/50",
};

export function StatCard({ label, value, sub, icon, color = "default" }: StatCardProps) {
  return (
    <div
      className={`bg-gray-900 rounded-xl p-5 border ${colorMap[color]} flex flex-col gap-1`}
    >
      <div className="flex items-center gap-2 text-gray-400 text-sm font-medium">
        {icon && <span>{icon}</span>}
        {label}
      </div>
      <div className="text-2xl font-bold text-white mt-1">{value}</div>
      {sub && <div className="text-xs text-gray-500">{sub}</div>}
    </div>
  );
}
