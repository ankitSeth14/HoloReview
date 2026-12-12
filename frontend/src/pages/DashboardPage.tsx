import type { AuditHistoryItem } from "../hooks/useAudit";
import type { AuditResponse } from "../types/audit";

interface Props {
  history: AuditHistoryItem[];
  onStartNew: () => void;
  onSelectAudit: (audit: AuditResponse) => void;
}

export function DashboardPage({
  history,
  onStartNew,
  onSelectAudit,
}: Props) {
  return (
    <div className="space-y-6">
      <div className="bg-white border border-slate-200 rounded-lg p-6 shadow-sm flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            CP Problem Quality Auditor
          </h1>
          <p className="text-sm text-slate-600 mt-1">
            Combine deterministic static checks with AI-assisted editorial,
            difficulty, and edge-case reviews before publication.
          </p>
        </div>
        <button
          onClick={onStartNew}
          className="bg-indigo-600 text-white px-5 py-2.5 rounded-md font-medium hover:bg-indigo-700"
        >
          + Start New Audit
        </button>
      </div>

      <div className="bg-white border border-slate-200 rounded-lg p-6 shadow-sm">
        <h2 className="text-lg font-semibold mb-3">
          Recent Audits (This Session)
        </h2>
        {history.length === 0 ? (
          <p className="text-sm text-slate-500">
            No audits run yet. Click "Start New Audit" and try the seeded flawed
            example.
          </p>
        ) : (
          <div className="divide-y">
            {history.map((item) => (
              <div
                key={item.audit_id}
                className="py-3 flex flex-wrap items-center justify-between gap-2"
              >
                <div>
                  <p className="font-medium text-slate-900">{item.title}</p>
                  <p className="text-xs text-slate-500">
                    {item.audit_id} • {item.total_findings} findings • Status:{" "}
                    {item.status}
                  </p>
                </div>
                <button
                  onClick={() => onSelectAudit(item.response)}
                  className="text-sm text-indigo-600 font-medium hover:underline"
                >
                  View Report →
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
