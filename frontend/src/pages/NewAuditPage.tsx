import type { AuditRequest } from "../types/audit";
import { ApiError } from "../services/auditApi";
import { ProblemInputForm } from "../components/ProblemInputForm";

interface Props {
  loading: boolean;
  error: ApiError | Error | null;
  onSubmit: (payload: AuditRequest) => void;
  onClearError: () => void;
}

export function NewAuditPage({
  loading,
  error,
  onSubmit,
  onClearError,
}: Props) {
  return (
    <div className="space-y-4">
      {error && (
        <div className="bg-red-50 border border-red-300 text-red-900 rounded-lg p-4 text-sm space-y-1">
          <div className="flex justify-between font-semibold">
            <span>Audit Failed: {error.message}</span>
            <button
              onClick={onClearError}
              className="text-red-700 hover:underline"
            >
              Dismiss
            </button>
          </div>
          {error instanceof ApiError && error.payload?.details?.length ? (
            <ul className="list-disc pl-5 text-xs">
              {error.payload.details.map((detail, index) => (
                <li key={index}>
                  {detail.field ? `${detail.field}: ` : ""}
                  {detail.issue}
                </li>
              ))}
            </ul>
          ) : null}
        </div>
      )}

      {loading && (
        <div className="bg-indigo-50 border border-indigo-200 text-indigo-900 rounded-lg p-4 text-sm font-medium">
          Running deterministic static checks and AI specialist review passes...
        </div>
      )}

      <ProblemInputForm loading={loading} onSubmit={onSubmit} />
    </div>
  );
}
