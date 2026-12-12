import type { Finding } from "../types/audit";

const SEVERITY_STYLES: Record<Finding["severity"], string> = {
  critical: "bg-red-100 text-red-800 border-red-300",
  high: "bg-orange-100 text-orange-800 border-orange-300",
  medium: "bg-amber-100 text-amber-800 border-amber-300",
  low: "bg-blue-100 text-blue-800 border-blue-300",
  info: "bg-slate-100 text-slate-700 border-slate-300",
};

export function FindingCard({ finding }: { finding: Finding }) {
  return (
    <div className="bg-white border border-slate-200 rounded-lg p-4 shadow-sm space-y-2.5">
      <div className="flex flex-wrap items-center gap-2">
        <span
          className={`text-xs font-semibold uppercase px-2 py-0.5 rounded border ${SEVERITY_STYLES[finding.severity]}`}
        >
          {finding.severity}
        </span>
        <span
          className={`text-xs font-medium px-2 py-0.5 rounded ${
            finding.source === "static"
              ? "bg-indigo-100 text-indigo-800"
              : "bg-purple-100 text-purple-800"
          }`}
        >
          {finding.source === "static" ? "Static Engine" : "AI Review"}
        </span>
        <span className="text-xs bg-slate-100 text-slate-600 px-2 py-0.5 rounded">
          {finding.category}
        </span>
        <span className="text-xs text-slate-500 ml-auto">
          {finding.verification_status.replace(/_/g, " ")} •{" "}
          {Math.round(finding.confidence * 100)}%
        </span>
      </div>

      <h4 className="font-semibold text-slate-900">{finding.title}</h4>

      <div className="bg-slate-50 border border-slate-200 rounded p-2.5 text-xs font-mono text-slate-700 whitespace-pre-wrap">
        <span className="font-sans font-semibold text-slate-500 block mb-1">
          Evidence:
        </span>
        {finding.evidence}
      </div>

      <p className="text-sm text-slate-700">{finding.explanation}</p>

      <div className="text-sm bg-emerald-50 border border-emerald-200 rounded p-2.5 text-emerald-900">
        <span className="font-semibold">Recommendation: </span>
        {finding.recommendation}
      </div>
    </div>
  );
}
