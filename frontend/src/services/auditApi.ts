import type { AuditRequest, AuditResponse, ErrorResponse, HealthResponse } from "../types/audit";
import { MOCK_AUDIT_RESPONSE } from "./mockData";

/**
 * Single API client layer for HOLOREVIEW (Owner: Aritri).
 * UI components must call functions here instead of invoking fetch() directly.
 */

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000").replace(/\/$/, "");
const USE_MOCK_API = (import.meta.env.VITE_USE_MOCK_API ?? "true") === "true";

export class ApiError extends Error {
  status: number;
  payload: ErrorResponse | null;

  constructor(message: string, status: number, payload: ErrorResponse | null = null) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.payload = payload;
  }
}

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let errorBody: ErrorResponse | null = null;
    try {
      errorBody = (await response.json()) as ErrorResponse;
    } catch {
      errorBody = null;
    }
    throw new ApiError(
      errorBody?.message ?? `Request failed with status ${response.status}`,
      response.status,
      errorBody
    );
  }
  return (await response.json()) as T;
}

export async function checkHealth(): Promise<HealthResponse> {
  if (USE_MOCK_API) {
    return {
      status: "ok",
      service: "holoreview-mock",
      version: "0.1.0",
      ai_provider_configured: true,
      ai_provider: "mock",
    };
  }
  const response = await fetch(`${API_BASE_URL}/api/health`);
  return handleResponse<HealthResponse>(response);
}

export async function submitAudit(payload: AuditRequest): Promise<AuditResponse> {
  if (USE_MOCK_API) {
    await new Promise((resolve) => setTimeout(resolve, 400));
    return MOCK_AUDIT_RESPONSE;
  }
  const response = await fetch(`${API_BASE_URL}/api/audit`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return handleResponse<AuditResponse>(response);
}

export async function getAuditById(auditId: string): Promise<AuditResponse> {
  if (USE_MOCK_API) {
    return { ...MOCK_AUDIT_RESPONSE, audit_id: auditId };
  }
  const response = await fetch(`${API_BASE_URL}/api/audit/${encodeURIComponent(auditId)}`);
  return handleResponse<AuditResponse>(response);
}
