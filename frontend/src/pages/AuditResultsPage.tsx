import type { AuditResponse } from "../types/audit";
import { FindingCard } from "../components/FindingCard";
import { exportAuditJson, exportAuditMarkdown } from "../utils/export";

export function AuditResultsPage({ audit }: { audit: AuditResponse }) {
  const {
    summary,
    difficulty,
    complexity_assessment,
    findings,
    edge_cases,
    verification_metadata,
  } = audit;

  return (
    <div className="space-y-6">
      {(audit.status === "partial" ||
        verification_metadata.warnings.length > 0) && (
        <div className="bg-amber-50 border border-amber-300 text-amber-900 rounded-lg p-4 text-sm">
          <p className="font-semibold">
            Partial Analysis Warning (Status: {audit.status})
          </p>
          {verification_metadata.warnings.map((warning, index) => (
            <p key={index} className="text-xs mt-1">
              • {warning}
            </p>
          ))}
        </div>
      )}

      <div className="bg-white border border-slate-200 rounded-lg p-6 shadow-sm space-y-4">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <span className="text-xs font-mono text-slate-500">
              {audit.audit_id}
            </span>
            <h1 className="text-2xl font-bold text-slate-900 mt-0.5">
              {summary.overall_verdict}
            </h1>
            <p className="text-sm text-slate-600 mt-1">{summary.overview}</p>
          </div>
          <div className="no-print flex flex-wrap gap-2">
            <button
              onClick={() => exportAuditJson(audit)}
              className="text-xs bg-slate-100 hover:bg-slate-200 px-3 py-1.5 rounded font-medium"
            >
              Export JSON
            </button>
            <button
              onClick={() => exportAuditMarkdown(audit)}
              className="text-xs bg-slate-100 hover:bg-slate-200 px-3 py-1.5 rounded font-medium"
            >
              Export Markdown
            </button>
            <button
              onClick={() => window.print()}
              className="text-xs bg-indigo-600 text-white hover:bg-indigo-700 px-3 py-1.5 rounded font-medium"
            >
              Print Report
            </button>
          </div>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 pt-2">
          {(["critical", "high", "medium", "low", "info"] as const).map(
            (severity) => (
              <div
                key={severity}
                className="bg-slate-50 border border-slate-200 rounded p-3 text-center"
              >
                <div className="text-xl font-bold text-slate-900">
                  {summary.counts_by_severity[severity] ?? 0}
                </div>
                <div className="text-xs uppercase text-slate-500">
                  {severity}
                </div>
              </div>
            )
          )}
        </div>
      </div>

      <div className="grid md:grid-cols-2 gap-4">
        <div className="bg-white border border-slate-200 rounded-lg p-5 shadow-sm space-y-2">
          <h2 className="font-semibold text-slate-900">
            Difficulty Calibration
          </h2>
          {difficulty ? (
            <>
              <div className="text-lg font-bold text-indigo-700">
                {difficulty.estimated_rating_range}{" "}
                <span className="text-sm font-normal uppercase text-slate-500">
                  ({difficulty.band})
                </span>
              </div>
              <div className="flex flex-wrap gap-1.5">
                {difficulty.prerequisite_tags.map((tag) => (
                  <span
                    key={tag}
                    className="text-xs bg-indigo-50 text-indigo-700 px-2 py-0.5 rounded"
                  >
                    {tag}
                  </span>
                ))}
              </div>
              <p className="text-sm text-slate-700">{difficulty.rationale}</p>
            </>
          ) : (
            <p className="text-sm text-slate-500">
              Difficulty assessment unavailable.
            </p>
          )}
        </div>

        <div className="bg-white border border-slate-200 rounded-lg p-5 shadow-sm space-y-2">
          <h2 className="font-semibold text-slate-900">
            Complexity Assessment
          </h2>
          <div className="text-sm font-mono">
            Time: <strong>{complexity_assessment.expected_time_complexity}</strong>{" "}
            | Space:{" "}
            <strong>{complexity_assessment.expected_space_complexity}</strong>
          </div>
          <div className="text-xs font-semibold uppercase inline-block px-2 py-0.5 rounded bg-slate-100">
            Verdict: {complexity_assessment.verdict.replace(/_/g, " ")}
          </div>
          <ul className="list-disc pl-5 text-sm text-slate-700 space-y-1">
            {complexity_assessment.notes.map((note, index) => (
              <li key={index}>{note}</li>
            ))}
          </ul>
        </div>
      </div>

      <div className="space-y-3">
        <h2 className="text-lg font-semibold">Findings ({findings.length})</h2>
        {findings.length === 0 ? (
          <p className="text-sm text-slate-500">No issues flagged.</p>
        ) : (
          findings.map((finding) => (
            <FindingCard finding={finding} key={finding.id} />
          ))
        )}
      </div>

      {edge_cases.length > 0 && (
        <div className="bg-white border border-slate-200 rounded-lg p-5 shadow-sm space-y-3">
          <h2 className="text-lg font-semibold">
            Suggested Edge Cases ({edge_cases.length})
          </h2>
          <div className="grid sm:grid-cols-2 gap-3">
            {edge_cases.map((edgeCase, index) => (
              <div
                key={index}
                className="border border-slate-200 rounded p-3 space-y-1.5"
              >
                <div className="flex items-center justify-between">
                  <span className="font-medium text-sm">{edgeCase.title}</span>
                  <button
                    onClick={() =>
                      navigator.clipboard.writeText(edgeCase.input_example)
                    }
                    className="no-print text-xs text-indigo-600 hover:underline"
                  >
                    Copy
                  </button>
                </div>
                <pre className="bg-slate-50 p-2 rounded text-xs font-mono overflow-x-auto">
                  {edgeCase.input_example}
                </pre>
                <p className="text-xs text-slate-600">
                  {edgeCase.expected_issue}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
