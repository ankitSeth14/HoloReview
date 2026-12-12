import type { ReactNode } from "react";

export type Tab = "dashboard" | "new" | "results";

interface LayoutProps {
  activeTab: Tab;
  onTabChange: (tab: Tab) => void;
  hasResult: boolean;
  children: ReactNode;
}

export function Layout({
  activeTab,
  onTabChange,
  hasResult,
  children,
}: LayoutProps) {
  const isMock = (import.meta.env.VITE_USE_MOCK_API ?? "true") === "true";

  return (
    <div className="min-h-screen flex flex-col">
      <nav className="no-print bg-slate-900 text-white px-4 sm:px-6 py-3 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <span className="font-bold tracking-tight text-lg">HOLOREVIEW</span>
          <span
            className={`text-xs px-2 py-0.5 rounded font-medium ${
              isMock
                ? "bg-amber-500/20 text-amber-300"
                : "bg-emerald-500/20 text-emerald-300"
            }`}
          >
            {isMock ? "Demo / Mock Mode" : "Live API"}
          </span>
        </div>
        <div className="flex gap-2 text-sm">
          {(["dashboard", "new", "results"] as Tab[]).map((tab) => (
            <button
              key={tab}
              disabled={tab === "results" && !hasResult}
              onClick={() => onTabChange(tab)}
              className={`px-3 py-1.5 rounded transition ${
                activeTab === tab
                  ? "bg-indigo-600 text-white"
                  : "text-slate-300 hover:bg-slate-800 disabled:opacity-40 disabled:cursor-not-allowed"
              }`}
            >
              {tab === "dashboard"
                ? "Dashboard"
                : tab === "new"
                  ? "New Audit"
                  : "Results"}
            </button>
          ))}
        </div>
      </nav>
      <main className="flex-1 max-w-6xl w-full mx-auto px-4 sm:px-6 py-6">
        {children}
      </main>
    </div>
  );
}
