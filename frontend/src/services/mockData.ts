import type { AuditResponse } from "../types/audit";

/**
 * Contract-compliant mock response for independent frontend development (Aritri).
 * Enabled when VITE_USE_MOCK_API=true.
 */
export const MOCK_AUDIT_RESPONSE: AuditResponse = {
  audit_id: "aud_mock_7f3c9b12",
  status: "completed",
  difficulty: {
    estimated_rating_range: "800–1000",
    band: "easy",
    confidence: 0.78,
    prerequisite_tags: ["sorting", "greedy", "integer overflow"],
    rationale:
      "Finding the maximum product of two distinct elements reduces to tracking the two largest and two smallest integers.",
  },
  summary: {
    overall_verdict: "Needs Revision",
    overview:
      "Multiple critical issues found: N=1 edge case violation, O(N^2) TLE risk, and 32-bit integer overflow.",
    total_findings: 3,
    counts_by_severity: { critical: 2, high: 1, medium: 0, low: 0, info: 0 },
    counts_by_source: { static: 3, ai: 0 },
  },
  findings: [
    {
      id: "fnd_001",
      category: "complexity",
      severity: "critical",
      title: "O(N^2) likely exceeds time limit for N = 200,000",
      evidence: "N <= 200000 with O(N^2) gives ~4.0e10 operations vs ~1.0e8 budget (1.0s).",
      explanation: "A nested loop solution will receive TLE on maximal test cases.",
      recommendation: "Use an O(N) single-pass or O(N log N) sorting solution, or lower N <= 10^4.",
      source: "static",
      confidence: 0.95,
      verification_status: "heuristic_warning",
    },
    {
      id: "fnd_002",
      category: "overflow",
      severity: "critical",
      title: "Product A_i * A_j overflows 32-bit signed integer",
      evidence: "(-10^9) * (-10^9) = 10^18 > 2^31 - 1 (2,147,483,647).",
      explanation: "Reference snippet uses `int` which causes signed integer overflow.",
      recommendation: "Use 64-bit signed integer (`long long` / `int64_t`) for products and `ans`.",
      source: "static",
      confidence: 1.0,
      verification_status: "verified_deterministic",
    },
    {
      id: "fnd_003",
      category: "constraints",
      severity: "high",
      title: "Constraint allows N = 1 for a problem requiring two distinct elements",
      evidence: "constraints: `1 <= N <= 200000`; statement: `two distinct elements`.",
      explanation: "No pair of distinct elements exists when N = 1.",
      recommendation: "Tighten lower bound to `2 <= N <= 200000`.",
      source: "static",
      confidence: 1.0,
      verification_status: "verified_deterministic",
    },
  ],
  edge_cases: [
    {
      title: "Two large negative numbers",
      input_example: "3\n-1000000000 -1000000000 5",
      expected_issue: "Greedy tracking only top 2 positives returns -5e9 instead of 1e18.",
      source: "ai",
    },
  ],
  complexity_assessment: {
    expected_time_complexity: "O(N^2)",
    expected_space_complexity: "O(N)",
    estimated_max_operations: 40_000_000_000,
    time_limit_budget_ops: 100_000_000,
    verdict: "likely_tle",
    notes: ["Estimated operations exceed 1.0s heuristic budget by ~400x."],
  },
  recommendations: [
    "Tighten constraint to 2 <= N <= 200000.",
    "Switch reference implementation and editorial guidance to 64-bit integers.",
    "Update intended algorithm to O(N) tracking of min/max pairs.",
  ],
  verification_metadata: {
    static_engine_status: "completed",
    ai_engine_status: "completed",
    specialist_statuses: {
      statement_auditor: "completed",
      editorial_reviewer: "completed",
      difficulty_calibrator: "completed",
      edge_case_analyst: "completed",
    },
    warnings: ["Mock data active (VITE_USE_MOCK_API=true)."],
    created_at: new Date().toISOString(),
    duration_ms: 420,
  },
};
