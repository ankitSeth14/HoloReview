/**
 * HOLOREVIEW Shared TypeScript Contract (v1)
 * Mirrors backend/app/schemas/ and docs/api/API_CONTRACT.md 1:1.
 * Do not diverge from backend schemas without updating both + API_CONTRACT.md.
 */

export type FindingCategory =
  | "statement"
  | "constraints"
  | "complexity"
  | "overflow"
  | "samples"
  | "editorial"
  | "edge_case"
  | "technical_risk";

export type FindingSeverity = "critical" | "high" | "medium" | "low" | "info";
export type FindingSource = "static" | "ai";
export type VerificationStatus =
  | "verified_deterministic"
  | "heuristic_warning"
  | "requires_manual_verification"
  | "ai_suggested";

export type EngineStatus = "completed" | "partial" | "failed" | "skipped";
export type AuditStatus = "completed" | "partial" | "failed";
export type ComplexityVerdict = "ok" | "borderline" | "likely_tle" | "unknown";

export interface SampleCase {
  input: string;
  output: string;
}

export interface AuditOptions {
  include_ai: boolean;
  include_static: boolean;
}

export interface AuditRequest {
  title: string;
  statement: string;
  input_format: string;
  output_format: string;
  constraints: string;
  samples: SampleCase[];
  intended_algorithm: string;
  expected_time_complexity: string;
  expected_space_complexity: string;
  reference_implementation?: string | null;
  editorial?: string | null;
  time_limit_seconds?: number;
  memory_limit_mb?: number;
  options?: AuditOptions;
}

export interface Finding {
  id: string;
  category: FindingCategory;
  severity: FindingSeverity;
  title: string;
  evidence: string;
  explanation: string;
  recommendation: string;
  source: FindingSource;
  confidence: number;
  verification_status: VerificationStatus;
}

export interface EdgeCase {
  title: string;
  input_example: string;
  expected_issue: string;
  source: FindingSource;
}

export interface ComplexityAssessment {
  expected_time_complexity: string;
  expected_space_complexity: string;
  estimated_max_operations: number | null;
  time_limit_budget_ops: number | null;
  verdict: ComplexityVerdict;
  notes: string[];
}

export interface DifficultyAssessment {
  estimated_rating_range: string;
  band: "beginner" | "easy" | "medium" | "hard" | "expert" | "unknown";
  confidence: number;
  prerequisite_tags: string[];
  rationale: string;
}

export interface AuditSummary {
  overall_verdict: string;
  overview: string;
  total_findings: number;
  counts_by_severity: Record<string, number>;
  counts_by_source: Record<string, number>;
}

export interface VerificationMetadata {
  static_engine_status: EngineStatus;
  ai_engine_status: EngineStatus;
  specialist_statuses: Record<string, EngineStatus>;
  warnings: string[];
  created_at: string;
  duration_ms: number;
}

export interface AuditResponse {
  audit_id: string;
  status: AuditStatus;
  difficulty: DifficultyAssessment | null;
  summary: AuditSummary;
  findings: Finding[];
  edge_cases: EdgeCase[];
  complexity_assessment: ComplexityAssessment;
  recommendations: string[];
  verification_metadata: VerificationMetadata;
}

export interface HealthResponse {
  status: "ok";
  service: string;
  version: string;
  ai_provider_configured: boolean;
  ai_provider: string;
}

export interface ErrorDetail {
  field: string | null;
  issue: string;
}

export interface ErrorResponse {
  error_code: string;
  message: string;
  details: ErrorDetail[];
  request_id: string;
}
