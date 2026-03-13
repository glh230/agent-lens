import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AgentLens — AI Agent Observability",
  description:
    "Monitor your AI agents: track runs, costs, latency, and errors across every LLM provider.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="bg-gray-950 text-gray-100 min-h-screen antialiased">
        <nav className="border-b border-gray-800 bg-gray-900 px-6 py-3 flex items-center gap-3">
          <span className="text-xl">🔭</span>
          <span className="font-bold text-white text-lg tracking-tight">AgentLens</span>
          <span className="text-gray-500 text-sm ml-1">v0.1.0</span>
          <div className="ml-auto flex gap-4 text-sm text-gray-400">
            <a href="/" className="hover:text-white transition-colors">Dashboard</a>
            <a href="/runs" className="hover:text-white transition-colors">Runs</a>
            <a href="/agents" className="hover:text-white transition-colors">Agents</a>
          </div>
        </nav>
        <main className="max-w-7xl mx-auto px-6 py-8">{children}</main>
      </body>
    </html>
  );
}
