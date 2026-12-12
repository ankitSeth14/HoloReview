import { useCallback, useState } from "react";
import type { AuditRequest, AuditResponse } from "../types/audit";
import { submitAudit } from "../services/auditApi";

export interface AuditHistoryItem {
  audit_id: string;
  title: string;
  verdict: string;
  status: AuditResponse["status"];
  total_findings: number;
  created_at: string;
  response: AuditResponse;
}

export function useAudit() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);
  const [result, setResult] = useState<AuditResponse | null>(null);
  const [history, setHistory] = useState<AuditHistoryItem[]>([]);

  const runAudit = useCallback(async (payload: AuditRequest) => {
    setLoading(true);
    setError(null);
    try {
      const data = await submitAudit(payload);
      setResult(data);
      setHistory((previous) => [
        {
          audit_id: data.audit_id,
          title: payload.title,
          verdict: data.summary.overall_verdict,
          status: data.status,
          total_findings: data.summary.total_findings,
          created_at: data.verification_metadata.created_at,
          response: data,
        },
        ...previous,
      ]);
      return data;
    } catch (err) {
      const parsed =
        err instanceof Error ? err : new Error("Unexpected error during audit.");
      setError(parsed);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  return {
    loading,
    error,
    result,
    setResult,
    history,
    runAudit,
    clearError: () => setError(null),
  };
}
